"""Deterministic data ingestion, normalization, DuckDB build, and audit checks."""

from __future__ import annotations

import json
import os
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

import duckdb
import pandas as pd

from .config import (
    CITY_ALIASES,
    DATA_CLEANED_DIR,
    DATA_RAW_DIR,
    DATA_WAREHOUSE_PATH,
    SQL_DIR,
    get_logger,
    load_cost_parameters,
)

logger = get_logger(__name__)

DEFAULT_DATASET_URL = (
    "https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip"
)
REQUIRED_RAW_FILES = (
    "orders.csv",
    "customers.csv",
    "stores.csv",
    "riders.csv",
    "experiment_assignment.csv",
    "cost_rider_by_hour.csv",
    "cost_sheet.json",
)


def ensure_raw_data(raw_dir: Path = DATA_RAW_DIR) -> Path:
    """Ensure raw extracted competition CSVs exist, downloading if deployed cleanly."""
    if all((raw_dir / fname).exists() for fname in REQUIRED_RAW_FILES):
        return raw_dir

    url = os.getenv("NIGHTPULSE_DATASET_URL", DEFAULT_DATASET_URL)
    zip_path = raw_dir.parent / "zippto_night_owl_v1.1.zip"
    raw_dir.mkdir(parents=True, exist_ok=True)
    if not zip_path.exists():
        logger.info("Raw dataset missing locally; downloading official archive from %s", url)
        urllib.request.urlretrieve(url, zip_path)
    with zipfile.ZipFile(zip_path, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            raise ValueError(f"Corrupted ZIP archive entry detected: {bad}")
        zf.extractall(raw_dir)
    if not all((raw_dir / fname).exists() for fname in REQUIRED_RAW_FILES):
        raise FileNotFoundError(f"Missing expected files in {raw_dir} after extraction")
    return raw_dir


def verify_duplicate_conflicts_and_integrity(con: duckdb.DuckDBPyConnection) -> dict[str, Any]:
    """Run programmatic integrity assertions on staged and cleaned DuckDB tables."""
    unmapped_cities = con.execute(
        "SELECT COUNT(*) FROM staged_orders WHERE city_clean IS NULL"
    ).fetchone()[0]
    if unmapped_cities != 0:
        raise ValueError(f"Unmapped cities detected: {unmapped_cities}")

    conflicts = con.execute(
        """
        SELECT COUNT(*) FROM (
            SELECT order_id
            FROM staged_orders
            GROUP BY order_id
            HAVING COUNT(*) > 1 AND (
                COUNT(DISTINCT customer_id) > 1
                OR COUNT(DISTINCT store_id) > 1
                OR COUNT(DISTINCT rider_id) > 1
                OR COUNT(DISTINCT city_clean) > 1
                OR COUNT(DISTINCT created_at_ist) > 1
                OR COUNT(DISTINCT status) > 1
                OR COUNT(DISTINCT gmv) > 1
                OR COUNT(DISTINCT discount) > 1
                OR COUNT(DISTINCT delivery_fee) > 1
                OR COUNT(DISTINCT COALESCE(promo_code, '')) > 1
                OR COUNT(DISTINCT promised_minutes) > 1
                OR COUNT(DISTINCT COALESCE(delivered_minutes, -1)) > 1
                OR COUNT(DISTINCT is_test) > 1
            )
        ) t
        """
    ).fetchone()[0]
    if conflicts != 0:
        raise ValueError(f"Normalized conflicts found across duplicate order_ids: {conflicts}")

    orphan_refunds = con.execute(
        """
        SELECT COUNT(*) FROM clean_refunds r
        LEFT JOIN clean_delivered_orders d ON r.parent_order_id = d.order_id
        WHERE d.order_id IS NULL
        """
    ).fetchone()[0]
    if orphan_refunds != 0:
        raise ValueError(f"Orphan refund rows found without delivered parent: {orphan_refunds}")

    exact_dups_count = con.execute(
        """
        SELECT (SELECT COUNT(*) FROM raw_orders) - (
            SELECT COUNT(*) FROM (
                SELECT DISTINCT
                    order_id, customer_id, store_id, rider_id, city_raw,
                    created_at_raw, source_system, status, gmv, discount,
                    delivery_fee, promo_code, promised_minutes, delivered_minutes, is_test
                FROM raw_orders
            )
        )
        """
    ).fetchone()[0]

    dup_breakdown = con.execute(
        """
        WITH dup_pairs AS (
            SELECT
                order_id,
                STRING_AGG(source_system, '+' ORDER BY source_system) AS pair_type,
                MAX(CASE WHEN is_test THEN 1 ELSE 0 END) AS is_test_flag,
                MAX(status) AS status
            FROM staged_orders
            GROUP BY order_id
            HAVING COUNT(*) > 1
        )
        SELECT pair_type, is_test_flag, status, COUNT(*) AS cnt
        FROM dup_pairs
        GROUP BY 1, 2, 3
        ORDER BY 1, 2, 3
        """
    ).fetchdf()

    refund_boundary_stats = con.execute(
        """
        SELECT
            COUNT(*) AS total_refunds,
            SUM(CASE WHEN (EXTRACT(HOUR FROM refund_created_at_ist) IN (0,1,2,3)) != parent_is_night THEN 1 ELSE 0 END) AS crosses_night_day,
            SUM(CASE WHEN (refund_created_at_ist >= TIMESTAMP '2026-09-28 00:00:00') != parent_since_launch THEN 1 ELSE 0 END) AS crosses_launch,
            MIN(DATEDIFF('second', parent_created_at_ist, refund_created_at_ist)) AS min_lag_sec,
            MAX(DATEDIFF('second', parent_created_at_ist, refund_created_at_ist)) AS max_lag_sec
        FROM clean_refunds
        """
    ).fetchdf().to_dict(orient="records")[0]

    store_night_stats = con.execute(
        """
        SELECT
            COUNT(*) AS total_store_nights,
            SUM(CASE WHEN night_orders = 0 THEN 1 ELSE 0 END) AS zero_order_store_nights,
            SUM(store_night_cost_inr) AS total_fixed_store_cost_inr,
            SUM(night_orders) AS total_night_orders
        FROM store_night_grid
        """
    ).fetchdf().to_dict(orient="records")[0]

    audit_row = con.execute("SELECT * FROM cleaning_audit_log").fetchdf().to_dict(orient="records")[0]
    audit_row["exact_string_duplicates_removed"] = int(exact_dups_count)
    audit_row["normalized_duplicate_conflicts"] = int(conflicts)
    audit_row["format_or_spelling_duplicates_removed"] = int(
        audit_row["duplicate_order_id_rows_removed"] - exact_dups_count
    )
    audit_row["unmapped_cities"] = int(unmapped_cities)
    audit_row["orphan_refunds"] = int(orphan_refunds)
    audit_row["duplicate_pair_breakdown"] = dup_breakdown.to_dict(orient="records")
    audit_row["refund_boundary_stats"] = {k: int(v) for k, v in refund_boundary_stats.items()}
    audit_row["store_night_stats"] = {
        k: float(v) if "cost" in k else int(v) for k, v in store_night_stats.items()
    }
    return audit_row


def build_warehouse(
    raw_dir: Path = DATA_RAW_DIR,
    cleaned_dir: Path = DATA_CLEANED_DIR,
    db_path: Path = DATA_WAREHOUSE_PATH,
    force_rebuild: bool = True,
) -> dict[str, Any]:
    """Execute the SQL pipeline, verify integrity checks, and export Parquet + audit JSON."""
    ensure_raw_data(raw_dir)
    if not force_rebuild and db_path.exists() and (cleaned_dir / "audit_summary.json").exists():
        return json.loads((cleaned_dir / "audit_summary.json").read_text(encoding="utf-8"))

    cleaned_dir.mkdir(parents=True, exist_ok=True)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    cost_params = load_cost_parameters(raw_dir)

    sql_template = (SQL_DIR / "01_clean_pipeline.sql").read_text(encoding="utf-8")
    raw_dir_posix = raw_dir.resolve().as_posix()
    sql_rendered = (
        sql_template.replace("{{RAW_DIR}}", raw_dir_posix)
        .replace("{{GROSS_MARGIN}}", str(cost_params.gross_margin_on_goods))
        .replace("{{PACKAGING_COST}}", str(cost_params.packaging_cost_per_order))
        .replace("{{NIGHT_STORE_COST}}", str(cost_params.night_store_cost_per_store_per_night_inr))
    )

    if db_path.exists():
        db_path.unlink()

    con = duckdb.connect(str(db_path))
    try:
        con.execute(sql_rendered)
        audit_summary = verify_duplicate_conflicts_and_integrity(con)

        # Export cleaned analytical tables to Parquet for fast pandas/arrow consumption
        export_tables = (
            "clean_delivered_orders",
            "clean_orders_all_status",
            "clean_refunds",
            "store_night_grid",
            "experiment_users",
            "cleaning_audit_log",
        )
        for tbl in export_tables:
            out_pq = (cleaned_dir / f"{tbl}.parquet").resolve().as_posix()
            con.execute(f"COPY {tbl} TO '{out_pq}' (FORMAT PARQUET)")

        (cleaned_dir / "audit_summary.json").write_text(
            json.dumps(audit_summary, indent=2, default=str),
            encoding="utf-8",
        )
        logger.info(
            "NightPulse warehouse built successfully: %s delivered orders, %s store-nights",
            f"{audit_summary['clean_delivered_orders_16w']:,}",
            audit_summary["store_night_stats"]["total_store_nights"],
        )
        return audit_summary
    finally:
        con.close()


def ensure_warehouse_ready() -> Path:
    """Ensure the DuckDB warehouse exists locally (bootstrapping automatically if absent)."""
    if not DATA_WAREHOUSE_PATH.exists():
        build_warehouse(force_rebuild=True)
    return DATA_WAREHOUSE_PATH


def get_connection(read_only: bool = True) -> duckdb.DuckDBPyConnection:
    """Return a DuckDB connection to the NightPulse warehouse."""
    ensure_warehouse_ready()
    return duckdb.connect(str(DATA_WAREHOUSE_PATH), read_only=read_only)


def load_audit_summary() -> dict[str, Any]:
    """Load the generated cleaning audit summary dictionary."""
    ensure_warehouse_ready()
    audit_path = DATA_CLEANED_DIR / "audit_summary.json"
    if not audit_path.exists():
        return build_warehouse(force_rebuild=True)
    return json.loads(audit_path.read_text(encoding="utf-8"))


def canonicalize_city(raw_city: str) -> str:
    """Map raw city string variations and aliases to canonical city names."""
    key = str(raw_city).strip().lower()
    if key not in CITY_ALIASES:
        raise ValueError(f"Unknown city alias: {raw_city!r}")
    return CITY_ALIASES[key]

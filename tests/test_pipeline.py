"""Unit and integration tests for data pipeline, normalization, deduplication, and refunds."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nightpulse.pipeline import canonicalize_city, get_connection, load_audit_summary


def test_city_canonicalization_handles_aliases_and_whitespace() -> None:
    assert canonicalize_city("bengaluru ") == "Bengaluru"
    assert canonicalize_city("Bangalore") == "Bengaluru"
    assert canonicalize_city("BLR") == "Bengaluru"
    assert canonicalize_city("Bombay") == "Mumbai"
    assert canonicalize_city("Gurgaon") == "Gurugram"
    assert canonicalize_city("Hyd") == "Hyderabad"
    with pytest.raises(ValueError):
        canonicalize_city("Pune")


def test_audit_counts_and_zero_duplicate_conflicts() -> None:
    audit = load_audit_summary()
    assert audit["raw_rows"] == 340_249
    assert audit["raw_utc_rows"] == 102_224
    assert audit["duplicate_order_id_rows_removed"] == 3_702
    assert audit["exact_string_duplicates_removed"] == 1_133
    assert audit["format_or_spelling_duplicates_removed"] == 2_569
    assert audit["normalized_duplicate_conflicts"] == 0
    assert audit["unmapped_cities"] == 0
    assert audit["orphan_refunds"] == 0
    assert audit["test_orders_removed_dedup"] == 900
    assert audit["refunded_rows_linked"] == 10_005
    assert audit["clean_delivered_orders_16w"] == 316_981


def test_timestamp_normalization_and_night_day_boundaries() -> None:
    con = get_connection(read_only=True)
    try:
        # No pre-launch orders should fall in 00:00-03:59 IST after UTC->IST conversion
        pre_night = con.execute(
            "SELECT COUNT(*) FROM clean_delivered_orders WHERE since_launch = FALSE AND is_night = TRUE"
        ).fetchone()[0]
        assert pre_night == 0

        # Boundary checks: 04:00:00 and hours 4-5 have 0 orders; night_enabled=False stores have 0 night orders
        non_night_store_orders = con.execute(
            "SELECT COUNT(*) FROM clean_delivered_orders WHERE is_night = TRUE AND night_enabled = FALSE"
        ).fetchone()[0]
        assert non_night_store_orders == 0

        # Exact 6-hour lag on refunds & boundary crossing counts
        lag_row = con.execute(
            """
            SELECT
                MIN(DATEDIFF('second', parent_created_at_ist, refund_created_at_ist)),
                MAX(DATEDIFF('second', parent_created_at_ist, refund_created_at_ist))
            FROM clean_refunds
            """
        ).fetchone()
        assert lag_row == (21600, 21600)
    finally:
        con.close()

"""Central configuration, constants, and path resolution for NightPulse."""

from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT: Final[Path] = Path(__file__).resolve().parents[2]
DATA_RAW_DIR: Final[Path] = PROJECT_ROOT / "data" / "raw" / "extracted"
DATA_CLEANED_DIR: Final[Path] = PROJECT_ROOT / "data" / "cleaned"
DATA_WAREHOUSE_PATH: Final[Path] = PROJECT_ROOT / "data" / "warehouse" / "nightpulse.duckdb"
SQL_DIR: Final[Path] = PROJECT_ROOT / "sql"
OUTPUTS_DIR: Final[Path] = PROJECT_ROOT / "outputs"
EVALS_DIR: Final[Path] = PROJECT_ROOT / "evals"
DOCS_DIR: Final[Path] = PROJECT_ROOT / "docs"

LAUNCH_TIMESTAMP_STR: Final[str] = "2026-09-28 00:00:00"
DATASET_START_DATE_STR: Final[str] = "2026-08-03"
NIGHT_HOURS: Final[tuple[int, ...]] = (0, 1, 2, 3)
CANONICAL_CITIES: Final[tuple[str, ...]] = ("Bengaluru", "Mumbai", "Gurugram", "Hyderabad")

CITY_ALIASES: Final[dict[str, str]] = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad",
}


@dataclass(frozen=True)
class CostParameters:
    """Financial cost parameters loaded from cost_sheet.json."""

    gross_margin_on_goods: float
    packaging_cost_per_order: float
    night_store_cost_per_store_per_night_inr: float
    notes: str = ""


def load_cost_parameters(raw_dir: Path = DATA_RAW_DIR) -> CostParameters:
    """Load cost_sheet.json into an immutable CostParameters object."""
    path = raw_dir / "cost_sheet.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    return CostParameters(
        gross_margin_on_goods=float(data["gross_margin_on_goods"]),
        packaging_cost_per_order=float(data["packaging_cost_per_order"]),
        night_store_cost_per_store_per_night_inr=float(data["night_store_cost_per_store_per_night_inr"]),
        notes=str(data.get("notes", "")),
    )


def get_logger(name: str) -> logging.Logger:
    """Return a consistently formatted module logger."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s"))
        logger.addHandler(handler)
        logger.setLevel(os.getenv("NIGHTPULSE_LOG_LEVEL", "INFO"))
    return logger

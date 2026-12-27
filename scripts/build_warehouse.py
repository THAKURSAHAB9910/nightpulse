"""CLI helper to build the NightPulse DuckDB warehouse and inspect Q1-Q12."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nightpulse.pipeline import build_warehouse
from nightpulse.questions import compute_all_12_answers


def main() -> None:
    audit = build_warehouse(force_rebuild=True)
    print("=== WAREHOUSE AUDIT ===")
    for k, v in audit.items():
        if not isinstance(v, (list, dict)):
            print(f"  {k}: {v}")
    print("\n=== 12 VERIFIED BUSINESS ANSWERS ===")
    df, _ = compute_all_12_answers()
    for row in df.itertuples(index=False):
        print(f"{row.Question} | {row.Metric}\n  -> {row._2}")


if __name__ == "__main__":
    main()

"""Unit and reconciliation tests for contribution margin, refund bases, and zero-order store-nights."""

from __future__ import annotations

import sys
from pathlib import Path

import duckdb
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nightpulse.financials import (
    get_city_financials,
    get_pnl_decomposition,
    get_sensitivity_comparison,
    get_store_night_reconciliation,
)


def test_waterfall_reconciles_to_total_cm_and_avoid_double_counting() -> None:
    p = get_pnl_decomposition(day_part="Night", basis="primary")
    s1 = get_pnl_decomposition(day_part="Night", basis="1p_full_refund")
    s2 = get_pnl_decomposition(day_part="Night", basis="ex_refund")

    wf_sum = p["waterfall"].iloc[:-1]["total_inr"].sum()
    assert wf_sum == pytest.approx(p["total_cm"], abs=1e-6)
    assert p["fixed_store_cost"] == pytest.approx(16 * 56 * 2300.0, abs=1e-6)

    # Verify exact relationship without double-counting:
    # Primary removes 0.22 * R; 1P removes 1.00 * R; Ex-refund removes 0.00 * R
    assert (s2["total_cm"] - p["total_cm"]) == pytest.approx(0.22 * p["refunds"], abs=1e-4)
    assert (s2["total_cm"] - s1["total_cm"]) == pytest.approx(1.00 * p["refunds"], abs=1e-4)
    assert (p["total_cm"] - s1["total_cm"]) == pytest.approx(0.78 * p["refunds"], abs=1e-4)


def test_zero_order_store_nights_included_in_grid_allocation() -> None:
    """Synthetic verification that a store-night with 0 orders still adds ₹2,300 fixed cost."""
    con = duckdb.connect(":memory:")
    con.execute(
        """
        CREATE TABLE stores AS SELECT * FROM (VALUES
            ('S1', 'TestCity', TRUE),
            ('S2', 'TestCity', TRUE)
        ) t(store_id, city, night_enabled);
        CREATE TABLE dates AS SELECT * FROM (VALUES (DATE '2026-09-28'), (DATE '2026-09-29')) t(night_date);
        -- Only S1 had 2 orders on 2026-09-28; S2 and 2026-09-29 had ZERO orders!
        CREATE TABLE orders AS SELECT * FROM (VALUES
            ('S1', DATE '2026-09-28', 100.0),
            ('S1', DATE '2026-09-28', 100.0)
        ) t(store_id, order_date, var_cm);

        CREATE TABLE grid AS
        SELECT
            s.store_id,
            d.night_date,
            2300.0 AS store_cost,
            COALESCE(o.cnt, 0) AS orders,
            COALESCE(o.var_sum, 0.0) AS var_sum
        FROM stores s
        CROSS JOIN dates d
        LEFT JOIN (
            SELECT store_id, order_date, COUNT(*) AS cnt, SUM(var_cm) AS var_sum
            FROM orders GROUP BY 1, 2
        ) o ON s.store_id = o.store_id AND d.night_date = o.order_date;
        """
    )
    row = con.execute(
        "SELECT COUNT(*), SUM(CASE WHEN orders=0 THEN 1 ELSE 0 END), (SUM(var_sum) - SUM(store_cost)) / SUM(orders) FROM grid"
    ).fetchone()
    assert row[0] == 4
    assert row[1] == 3  # 3 zero-order store-nights!
    # Variable CM = 200; Fixed store cost = 4 * 2300 = 9200 -> (200 - 9200) / 2 = -4500/order
    assert row[2] == pytest.approx(-4500.0)


def test_sensitivity_and_city_financials_consistency() -> None:
    sens = get_sensitivity_comparison()
    assert len(sens) == 6
    city_fin = get_city_financials()
    assert len(city_fin) == 4
    assert city_fin["fixed_store_cost"].sum() == pytest.approx(16 * 56 * 2300.0)
    store_recon = get_store_night_reconciliation()
    assert len(store_recon) == 16
    assert store_recon["store_nights"].sum() == 896

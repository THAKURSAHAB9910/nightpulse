"""NightShift Scenario Simulator: assumptions-driven unit-economics sensitivity engine."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Literal

import pandas as pd

from .config import load_cost_parameters
from .financials import AccountingBasis, _basis_refund_multiplier
from .pipeline import get_connection


@dataclass(frozen=True)
class ScenarioConfig:
    """Explicit user-controlled assumptions for NightShift scenario exploration."""

    name: str = "Custom Scenario"
    city: str = "All Cities"
    basis: AccountingBasis = "primary"
    delivery_fee_inr: float | None = None      # None = keep observed blended delivery fee
    rider_cost_inr: float | None = None        # None = keep observed ₹58/order
    packaging_cost_inr: float | None = None    # None = keep observed ₹7/order
    store_cost_per_night_inr: float | None = None  # None = keep observed ₹2,300/store-night
    active_stores_per_city: int | None = None  # None = keep observed 4 stores/city
    volume_multiplier: float = 1.0             # 1.0 = observed volume
    aov_multiplier: float = 1.0                # 1.0 = observed AOV
    discount_multiplier: float = 1.0           # 0.0 = remove NIGHT15 promo; 1.0 = observed
    refund_rate_pct: float | None = None       # None = keep observed refund rate %


def get_observed_night_baseline(city: str = "All Cities") -> dict[str, Any]:
    """Retrieve exact observed post-launch night baseline parameters for the chosen city scope."""
    cost_params = load_cost_parameters()
    con = get_connection(read_only=True)
    try:
        where_city = "" if city == "All Cities" else "AND city_clean = ?"
        params = [] if city == "All Cities" else [city]
        ord_row = con.execute(
            f"""
            SELECT
                COUNT(*) AS orders,
                AVG(gmv) AS aov_gross,
                AVG(discount) AS avg_discount,
                AVG(delivery_fee) AS avg_delivery_fee,
                AVG(rider_cost_per_order) AS avg_rider_cost,
                SUM(refund_abs) / SUM(gmv) * 100.0 AS refund_rate_pct
            FROM clean_delivered_orders
            WHERE since_launch = TRUE AND is_night = TRUE {where_city}
            """,
            params,
        ).fetchdf().iloc[0]

        grid_where = "" if city == "All Cities" else "WHERE city = ?"
        grid_row = con.execute(
            f"""
            SELECT
                COUNT(DISTINCT store_id) AS active_stores,
                COUNT(DISTINCT night_date) AS nights_count,
                COUNT(*) AS store_nights,
                SUM(store_night_cost_inr) AS fixed_store_cost
            FROM store_night_grid
            {grid_where}
            """,
            params,
        ).fetchdf().iloc[0]
    finally:
        con.close()

    n_cities = 4 if city == "All Cities" else 1
    return {
        "city": city,
        "orders": int(ord_row["orders"]),
        "aov_gross": float(ord_row["aov_gross"]),
        "avg_discount": float(ord_row["avg_discount"]),
        "avg_delivery_fee": float(ord_row["avg_delivery_fee"]),
        "avg_rider_cost": float(ord_row["avg_rider_cost"]),
        "packaging_cost": float(cost_params.packaging_cost_per_order),
        "gross_margin_rate": float(cost_params.gross_margin_on_goods),
        "refund_rate_pct": float(ord_row["refund_rate_pct"]),
        "store_cost_per_night": float(cost_params.night_store_cost_per_store_per_night_inr),
        "active_stores": int(grid_row["active_stores"]),
        "active_stores_per_city": int(grid_row["active_stores"] // n_cities),
        "n_cities": n_cities,
        "nights_count": int(grid_row["nights_count"]),
        "store_nights": int(grid_row["store_nights"]),
        "fixed_store_cost": float(grid_row["fixed_store_cost"]),
    }


def run_scenario(cfg: ScenarioConfig) -> dict[str, Any]:
    """Simulate unit economics under explicit scenario assumptions (not a predictive forecast)."""
    base = get_observed_night_baseline(cfg.city)
    margin_rate = base["gross_margin_rate"]
    refund_mult = _basis_refund_multiplier(cfg.basis)

    def _compute_metrics(
        orders: float,
        aov: float,
        avg_disc: float,
        deliv_fee: float,
        rider_cost: float,
        pkg_cost: float,
        refund_pct: float,
        store_nights: float,
        store_cost_night: float,
    ) -> dict[str, float]:
        gross_gmv = orders * aov
        refunds = gross_gmv * (refund_pct / 100.0)
        net_gmv = gross_gmv - refunds
        discounts = orders * avg_disc
        delivery_fees = orders * deliv_fee
        net_revenue = margin_rate * (gross_gmv - discounts) + delivery_fees - refund_mult * refunds
        total_rider = orders * rider_cost
        total_pkg = orders * pkg_cost
        var_cm = net_revenue - total_rider - total_pkg
        fixed_cost = store_nights * store_cost_night
        total_cm = var_cm - fixed_cost
        var_cm_per_ord = var_cm / orders if orders > 0 else 0.0
        breakeven_orders_per_store_night = (
            store_cost_night / var_cm_per_ord if var_cm_per_ord > 0 else float("inf")
        )
        return {
            "orders": orders,
            "store_nights": store_nights,
            "orders_per_store_night": orders / store_nights if store_nights > 0 else 0.0,
            "gross_gmv": gross_gmv,
            "refunds": refunds,
            "net_gmv": net_gmv,
            "discounts": discounts,
            "delivery_fees": delivery_fees,
            "net_revenue": net_revenue,
            "rider_cost": total_rider,
            "packaging_cost": total_pkg,
            "variable_cm": var_cm,
            "variable_cm_per_order": var_cm_per_ord,
            "fixed_store_cost": fixed_cost,
            "total_cm": total_cm,
            "cm_per_order": total_cm / orders if orders > 0 else 0.0,
            "breakeven_orders_per_store_night": breakeven_orders_per_store_night,
        }

    baseline_metrics = _compute_metrics(
        orders=float(base["orders"]),
        aov=base["aov_gross"],
        avg_disc=base["avg_discount"],
        deliv_fee=base["avg_delivery_fee"],
        rider_cost=base["avg_rider_cost"],
        pkg_cost=base["packaging_cost"],
        refund_pct=base["refund_rate_pct"],
        store_nights=float(base["store_nights"]),
        store_cost_night=base["store_cost_per_night"],
    )

    sim_orders = float(base["orders"]) * max(0.01, cfg.volume_multiplier)
    sim_aov = base["aov_gross"] * max(0.10, cfg.aov_multiplier)
    sim_disc = base["avg_discount"] * max(0.0, cfg.discount_multiplier)
    sim_fee = base["avg_delivery_fee"] if cfg.delivery_fee_inr is None else float(cfg.delivery_fee_inr)
    sim_rider = base["avg_rider_cost"] if cfg.rider_cost_inr is None else float(cfg.rider_cost_inr)
    sim_pkg = base["packaging_cost"] if cfg.packaging_cost_inr is None else float(cfg.packaging_cost_inr)
    sim_refund_pct = base["refund_rate_pct"] if cfg.refund_rate_pct is None else float(cfg.refund_rate_pct)
    sim_store_cost = (
        base["store_cost_per_night"]
        if cfg.store_cost_per_night_inr is None
        else float(cfg.store_cost_per_night_inr)
    )
    stores_per_city = (
        base["active_stores_per_city"]
        if cfg.active_stores_per_city is None
        else max(1, int(cfg.active_stores_per_city))
    )
    sim_store_nights = float(stores_per_city * base["n_cities"] * base["nights_count"])

    scenario_metrics = _compute_metrics(
        orders=sim_orders,
        aov=sim_aov,
        avg_disc=sim_disc,
        deliv_fee=sim_fee,
        rider_cost=sim_rider,
        pkg_cost=sim_pkg,
        refund_pct=sim_refund_pct,
        store_nights=sim_store_nights,
        store_cost_night=sim_store_cost,
    )

    return {
        "scenario_name": cfg.name,
        "city": cfg.city,
        "basis": cfg.basis,
        "is_forecast": False,
        "methodology_note": (
            "Scenario outputs are deterministic sensitivity projections over the 8-week launch baseline, "
            "not predictive demand forecasts."
        ),
        "assumptions": asdict(cfg),
        "observed_baseline": baseline_metrics,
        "scenario_result": scenario_metrics,
        "delta_total_cm": scenario_metrics["total_cm"] - baseline_metrics["total_cm"],
        "delta_cm_per_order": scenario_metrics["cm_per_order"] - baseline_metrics["cm_per_order"],
    }


def get_standard_scenarios(city: str = "All Cities", basis: AccountingBasis = "primary") -> pd.DataFrame:
    """Evaluate Baseline, Upside (Fee + Store Consolidation + Refund Fix), and Downside presets."""
    presets = [
        ScenarioConfig(name="Observed Baseline (Actual 8-Week Blend)", city=city, basis=basis),
        ScenarioConfig(
            name="Upside: ₹25 Fee + 2 Hub Stores/City + 1.8% Refund",
            city=city,
            basis=basis,
            delivery_fee_inr=25.0,
            volume_multiplier=0.90,   # conservative -10% volume adjustment for removing free delivery
            active_stores_per_city=2,
            refund_rate_pct=1.81,     # parity with day operations
            discount_multiplier=0.50, # halve NIGHT15 subsidy
        ),
        ScenarioConfig(
            name="Downside: Permanent Free Delivery + ₹64 Rider + 3.5% Refund",
            city=city,
            basis=basis,
            delivery_fee_inr=0.0,
            rider_cost_inr=64.0,
            refund_rate_pct=3.50,
            volume_multiplier=1.00,   # Week-16 shows novelty lift already decayed to ~0%
        ),
    ]
    rows = []
    for preset in presets:
        res = run_scenario(preset)
        s = res["scenario_result"]
        rows.append(
            {
                "Scenario": preset.name,
                "Orders": round(s["orders"]),
                "Store-Nights": round(s["store_nights"]),
                "Orders / Store-Night": round(s["orders_per_store_night"], 1),
                "Net Revenue (₹)": round(s["net_revenue"], 2),
                "Fixed Store Cost (₹)": round(s["fixed_store_cost"], 2),
                "Variable CM / Order (₹)": round(s["variable_cm_per_order"], 2),
                "Net CM / Order (₹)": round(s["cm_per_order"], 2),
                "Total Night CM (₹)": round(s["total_cm"], 2),
                "Break-Even Orders / Store-Night": round(s["breakeven_orders_per_store_night"], 1),
            }
        )
    return pd.DataFrame(rows)

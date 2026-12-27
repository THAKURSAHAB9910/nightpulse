"""City comparison and transparent, sensitivity-checked City Opportunity Matrix."""

from __future__ import annotations

from typing import Mapping

import pandas as pd

from .experiment import get_subgroup_heterogeneity
from .financials import get_city_financials
from .pipeline import get_connection

DEFAULT_OPPORTUNITY_WEIGHTS: dict[str, float] = {
    "unit_economics": 0.40,     # Night CM / order & break-even proximity
    "demand_density": 0.25,     # Night orders per store-night
    "scale_gmv": 0.15,          # Post-launch Net GMV scale
    "operational_quality": 0.20,  # Low night refund rate + high on-time %
}


def get_city_benchmarks() -> pd.DataFrame:
    """Assemble full operational, financial, and experiment metrics across the 4 cities."""
    fin = get_city_financials()
    exp_city = get_subgroup_heterogeneity()["by_city"][
        ["City", "mean_control", "mean_treatment", "relative_lift_pct", "p_holm"]
    ].rename(
        columns={
            "City": "city",
            "mean_control": "exp_ctrl_orders_per_user",
            "mean_treatment": "exp_trt_orders_per_user",
            "relative_lift_pct": "exp_lift_pct",
            "p_holm": "exp_p_holm",
        }
    )

    con = get_connection(read_only=True)
    try:
        ops = con.execute(
            """
            SELECT
                city_clean AS city,
                AVG(gmv) AS night_aov_gross,
                AVG(rider_cost_per_order) AS avg_rider_cost,
                SUM(refund_abs) / SUM(gmv) * 100.0 AS night_refund_rate_pct,
                AVG(CASE WHEN is_on_time THEN 100.0 ELSE 0.0 END) AS night_on_time_pct,
                AVG(delivered_minutes) AS avg_delivery_minutes,
                COUNT(DISTINCT customer_id) AS active_night_customers
            FROM clean_delivered_orders
            WHERE since_launch = TRUE AND is_night = TRUE
            GROUP BY city_clean
            """
        ).fetchdf()

        tot_orders = con.execute(
            """
            SELECT
                city_clean AS city,
                COUNT(*) AS total_orders_since_launch,
                100.0 * SUM(CASE WHEN is_night THEN 1 ELSE 0 END) / COUNT(*) AS night_order_share_pct
            FROM clean_delivered_orders
            WHERE since_launch = TRUE
            GROUP BY city_clean
            """
        ).fetchdf()
    finally:
        con.close()

    df = (
        fin.merge(ops, on="city")
        .merge(tot_orders, on="city")
        .merge(exp_city, on="city")
    )
    df["fixed_store_cost_per_order"] = df["fixed_store_cost"] / df["night_orders"]
    df["density_vs_breakeven_25fee_pct"] = (
        df["orders_per_store_night"] / df["breakeven_orders_at_25_fee"] * 100.0
    )
    return df.sort_values("night_cm_per_order_primary", ascending=False).reset_index(drop=True)


def _minmax_0_to_100(series: pd.Series, higher_is_better: bool = True) -> pd.Series:
    lo = float(series.min())
    hi = float(series.max())
    if hi == lo:
        return pd.Series(50.0, index=series.index)
    norm = (series - lo) / (hi - lo)
    if not higher_is_better:
        norm = 1.0 - norm
    return norm * 100.0


def compute_city_opportunity_matrix(
    weights: Mapping[str, float] | None = None,
) -> pd.DataFrame:
    """Compute a transparent, min-max normalized City Opportunity Matrix with explicit weights."""
    w = dict(DEFAULT_OPPORTUNITY_WEIGHTS)
    if weights:
        for k, v in weights.items():
            if k in w:
                w[k] = max(0.0, float(v))
    w_sum = sum(w.values())
    if w_sum <= 0:
        raise ValueError("Sum of opportunity weights must be positive")
    w_norm = {k: v / w_sum for k, v in w.items()}

    df = get_city_benchmarks().copy()
    df["score_unit_economics"] = _minmax_0_to_100(df["night_cm_per_order_primary"], higher_is_better=True)
    df["score_demand_density"] = _minmax_0_to_100(df["orders_per_store_night"], higher_is_better=True)
    df["score_scale_gmv"] = _minmax_0_to_100(df["night_net_gmv"], higher_is_better=True)

    # Operational quality = 50% lower refund rate + 50% higher on-time %
    q_ref = _minmax_0_to_100(df["night_refund_rate_pct"], higher_is_better=False)
    q_otd = _minmax_0_to_100(df["night_on_time_pct"], higher_is_better=True)
    df["score_operational_quality"] = 0.5 * q_ref + 0.5 * q_otd

    df["opportunity_index"] = (
        w_norm["unit_economics"] * df["score_unit_economics"]
        + w_norm["demand_density"] * df["score_demand_density"]
        + w_norm["scale_gmv"] * df["score_scale_gmv"]
        + w_norm["operational_quality"] * df["score_operational_quality"]
    ).round(1)

    def _classify_stance(row: pd.Series) -> str:
        if row["night_cm_per_order_primary"] > -10 and row["orders_per_store_night"] >= row["breakeven_orders_at_25_fee"]:
            return "Scale with ₹25 Delivery Fee"
        if row["night_cm_per_order_primary"] > -20:
            return "Optimize & Re-Price Delivery"
        return "Consolidate Dark Stores / Pause"

    df["recommended_stance"] = df.apply(_classify_stance, axis=1)
    return df.sort_values("opportunity_index", ascending=False).reset_index(drop=True)

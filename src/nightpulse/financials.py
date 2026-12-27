"""Financial P&L decomposition, contribution margin sensitivities, and reconciliation."""

from __future__ import annotations

from typing import Any, Literal

import pandas as pd

from .pipeline import get_connection, load_audit_summary

AccountingBasis = Literal["primary", "1p_full_refund", "ex_refund"]


def _basis_refund_multiplier(basis: AccountingBasis) -> float:
    """Return total CM deduction per rupee of refund under each basis without double-counting."""
    if basis == "primary":
        return 0.22  # 22% margin loss on refunded GMV
    if basis == "1p_full_refund":
        return 1.00  # 22% lost margin + 78% unrecovered COGS
    if basis == "ex_refund":
        return 0.00  # Gross delivered order basis excluding refunds
    raise ValueError(f"Unsupported accounting basis: {basis!r}")


def get_pulse_summary() -> dict[str, Any]:
    """Return headline KPIs across the 16-week dataset and post-launch period."""
    audit = load_audit_summary()
    con = get_connection(read_only=True)
    try:
        post = con.execute(
            """
            SELECT
                day_part,
                COUNT(*) AS orders,
                SUM(gmv) AS gross_gmv,
                SUM(refund_abs) AS refund_abs,
                SUM(net_gmv) AS net_gmv,
                AVG(gmv) AS aov_gross,
                AVG(net_gmv) AS aov_net,
                AVG(CASE WHEN is_on_time THEN 1.0 ELSE 0.0 END) * 100.0 AS on_time_pct,
                SUM(refund_abs) / SUM(gmv) * 100.0 AS refund_rate_gmv_pct,
                AVG(CASE WHEN is_refunded THEN 1.0 ELSE 0.0 END) * 100.0 AS refund_order_pct,
                SUM(cm_var_primary) AS cm_var_primary,
                SUM(cm_var_1p_full_refund) AS cm_var_1p,
                SUM(cm_var_ex_refund) AS cm_var_ex_refund
            FROM clean_delivered_orders
            WHERE since_launch = TRUE
            GROUP BY day_part
            """
        ).fetchdf().set_index("day_part")

        fixed_store_cost = float(
            con.execute("SELECT SUM(store_night_cost_inr) FROM store_night_grid").fetchone()[0]
        )
        repeat_row = con.execute(
            """
            WITH c AS (
                SELECT customer_id, COUNT(*) AS n
                FROM clean_delivered_orders
                WHERE since_launch = TRUE AND is_night = TRUE
                GROUP BY customer_id
            )
            SELECT
                COUNT(*) AS active_night_customers,
                SUM(CASE WHEN n >= 2 THEN 1 ELSE 0 END) AS repeat_night_customers,
                100.0 * AVG(CASE WHEN n >= 2 THEN 1.0 ELSE 0.0 END) AS night_repeat_rate_pct
            FROM c
            """
        ).fetchdf().iloc[0]

        exp_row = con.execute(
            """
            SELECT
                AVG(CASE WHEN experiment_group = 'free_delivery' THEN night_orders END) AS trt_mean,
                AVG(CASE WHEN experiment_group = 'control' THEN night_orders END) AS ctrl_mean
            FROM experiment_users
            """
        ).fetchdf().iloc[0]
    finally:
        con.close()

    night_orders = int(post.loc["Night", "orders"])
    day_orders = int(post.loc["Day", "orders"])
    total_post = night_orders + day_orders

    night_cm_primary_total = float(post.loc["Night", "cm_var_primary"]) - fixed_store_cost
    night_cm_1p_total = float(post.loc["Night", "cm_var_1p"]) - fixed_store_cost
    day_cm_primary_total = float(post.loc["Day", "cm_var_primary"])
    day_cm_1p_total = float(post.loc["Day", "cm_var_1p"])

    ctrl_mean = float(exp_row["ctrl_mean"])
    trt_mean = float(exp_row["trt_mean"])
    exp_lift_pct = (trt_mean / ctrl_mean - 1.0) * 100.0

    return {
        "cleaned_delivered_orders_16w": int(audit["clean_delivered_orders_16w"]),
        "post_launch_orders": total_post,
        "night_orders": night_orders,
        "day_orders": day_orders,
        "night_order_share_pct": 100.0 * night_orders / total_post,
        "night_aov_gross": float(post.loc["Night", "aov_gross"]),
        "day_aov_gross": float(post.loc["Day", "aov_gross"]),
        "night_cm_per_order_primary": night_cm_primary_total / night_orders,
        "night_cm_per_order_1p": night_cm_1p_total / night_orders,
        "day_cm_per_order_primary": day_cm_primary_total / day_orders,
        "day_cm_per_order_1p": day_cm_1p_total / day_orders,
        "night_total_cm_primary": night_cm_primary_total,
        "night_total_cm_1p": night_cm_1p_total,
        "day_total_cm_primary": day_cm_primary_total,
        "night_fixed_store_cost": fixed_store_cost,
        "night_on_time_pct": float(post.loc["Night", "on_time_pct"]),
        "day_on_time_pct": float(post.loc["Day", "on_time_pct"]),
        "night_refund_rate_pct": float(post.loc["Night", "refund_rate_gmv_pct"]),
        "day_refund_rate_pct": float(post.loc["Day", "refund_rate_gmv_pct"]),
        "night_repeat_rate_pct": float(repeat_row["night_repeat_rate_pct"]),
        "active_night_customers": int(repeat_row["active_night_customers"]),
        "repeat_night_customers": int(repeat_row["repeat_night_customers"]),
        "experiment_control_orders_per_user": ctrl_mean,
        "experiment_treatment_orders_per_user": trt_mean,
        "experiment_lift_pct": exp_lift_pct,
    }


def get_pnl_decomposition(
    city: str | None = None,
    day_part: Literal["Night", "Day"] = "Night",
    basis: AccountingBasis = "primary",
) -> dict[str, Any]:
    """Compute complete P&L and per-order waterfall decomposition since launch."""
    con = get_connection(read_only=True)
    try:
        where_clauses = ["since_launch = TRUE", "day_part = ?"]
        params: list[Any] = [day_part]
        if city and city != "All Cities":
            where_clauses.append("city_clean = ?")
            params.append(city)
        where_sql = " AND ".join(where_clauses)

        row = con.execute(
            f"""
            SELECT
                COUNT(*) AS orders,
                SUM(gmv) AS gross_gmv,
                SUM(refund_abs) AS refund_abs,
                SUM(net_gmv) AS net_gmv,
                SUM(discount) AS discounts,
                SUM(delivery_fee) AS delivery_fees,
                SUM(rider_cost_per_order) AS rider_cost,
                SUM(packaging_cost) AS packaging_cost,
                AVG(gross_margin_on_goods) AS margin_rate
            FROM clean_delivered_orders
            CROSS JOIN cost_parameters
            WHERE {where_sql}
            """,
            params,
        ).fetchdf().iloc[0]

        if day_part == "Night":
            if city and city != "All Cities":
                grid_row = con.execute(
                    """
                    SELECT
                        COUNT(*) AS store_nights,
                        SUM(CASE WHEN night_orders = 0 THEN 1 ELSE 0 END) AS zero_order_store_nights,
                        SUM(store_night_cost_inr) AS fixed_store_cost
                    FROM store_night_grid
                    WHERE city = ?
                    """,
                    [city],
                ).fetchdf().iloc[0]
            else:
                grid_row = con.execute(
                    """
                    SELECT
                        COUNT(*) AS store_nights,
                        SUM(CASE WHEN night_orders = 0 THEN 1 ELSE 0 END) AS zero_order_store_nights,
                        SUM(store_night_cost_inr) AS fixed_store_cost
                    FROM store_night_grid
                    """
                ).fetchdf().iloc[0]
            store_nights = int(grid_row["store_nights"])
            zero_order_nights = int(grid_row["zero_order_store_nights"])
            fixed_store_cost = float(grid_row["fixed_store_cost"])
        else:
            store_nights = 0
            zero_order_nights = 0
            fixed_store_cost = 0.0
    finally:
        con.close()

    orders = int(row["orders"])
    gross_gmv = float(row["gross_gmv"])
    refunds = float(row["refund_abs"])
    discounts = float(row["discounts"])
    delivery_fees = float(row["delivery_fees"])
    rider_cost = float(row["rider_cost"])
    packaging_cost = float(row["packaging_cost"])
    margin_rate = float(row["margin_rate"])

    gross_commission = margin_rate * gross_gmv
    discount_drag = -margin_rate * discounts
    refund_drag = -_basis_refund_multiplier(basis) * refunds
    net_revenue_after_refund = gross_commission + discount_drag + delivery_fees + refund_drag
    variable_cm = net_revenue_after_refund - rider_cost - packaging_cost
    total_cm = variable_cm - fixed_store_cost

    waterfall_rows = [
        {"component": "Gross Merchandise Margin (22% of GMV)", "total_inr": gross_commission, "per_order_inr": gross_commission / orders, "kind": "positive"},
        {"component": "Promo Discount Margin Drag (22% of Discounts)", "total_inr": discount_drag, "per_order_inr": discount_drag / orders, "kind": "negative"},
        {"component": "Delivery Fee Revenue", "total_inr": delivery_fees, "per_order_inr": delivery_fees / orders, "kind": "positive"},
        {"component": f"Refund Impact ({basis})", "total_inr": refund_drag, "per_order_inr": refund_drag / orders, "kind": "negative"},
        {"component": "Rider Fulfillment Cost", "total_inr": -rider_cost, "per_order_inr": -rider_cost / orders, "kind": "negative"},
        {"component": "Packaging Cost (₹7/order)", "total_inr": -packaging_cost, "per_order_inr": -packaging_cost / orders, "kind": "negative"},
        {"component": "Night Store Fixed Cost (₹2,300/store-night)", "total_inr": -fixed_store_cost, "per_order_inr": -fixed_store_cost / orders, "kind": "negative"},
        {"component": "Net Contribution Margin", "total_inr": total_cm, "per_order_inr": total_cm / orders, "kind": "total"},
    ]

    return {
        "city": city or "All Cities",
        "day_part": day_part,
        "basis": basis,
        "orders": orders,
        "store_nights": store_nights,
        "zero_order_store_nights": zero_order_nights,
        "gross_gmv": gross_gmv,
        "refunds": refunds,
        "net_gmv": gross_gmv - refunds,
        "discounts": discounts,
        "delivery_fees": delivery_fees,
        "net_revenue_after_refund": net_revenue_after_refund,
        "rider_cost": rider_cost,
        "packaging_cost": packaging_cost,
        "variable_cm": variable_cm,
        "fixed_store_cost": fixed_store_cost,
        "total_cm": total_cm,
        "cm_per_order": total_cm / orders,
        "variable_cm_per_order": variable_cm / orders,
        "waterfall": pd.DataFrame(waterfall_rows),
    }


def get_sensitivity_comparison() -> pd.DataFrame:
    """Compare contribution margin per order across all 3 refund accounting bases."""
    rows = []
    for scope_city, day_part in [
        (None, "Night"),
        (None, "Day"),
        ("Bengaluru", "Night"),
        ("Mumbai", "Night"),
        ("Gurugram", "Night"),
        ("Hyderabad", "Night"),
    ]:
        p = get_pnl_decomposition(city=scope_city, day_part=day_part, basis="primary")
        s1 = get_pnl_decomposition(city=scope_city, day_part=day_part, basis="1p_full_refund")
        s2 = get_pnl_decomposition(city=scope_city, day_part=day_part, basis="ex_refund")
        rows.append(
            {
                "Segment": f"{scope_city or 'All Cities'} — {day_part}",
                "Orders": p["orders"],
                "Primary CM/Order (22% Net GMV)": round(p["cm_per_order"], 2),
                "1P Full-Refund CM/Order (−100%)": round(s1["cm_per_order"], 2),
                "Ex-Refund CM/Order (0%)": round(s2["cm_per_order"], 2),
                "Primary Total CM (₹)": round(p["total_cm"], 2),
                "1P Full-Refund Total CM (₹)": round(s1["total_cm"], 2),
            }
        )
    return pd.DataFrame(rows)


def get_city_financials() -> pd.DataFrame:
    """Return city-level night & day financial summary including break-even volume."""
    con = get_connection(read_only=True)
    try:
        df = con.execute(
            """
            WITH grid AS (
                SELECT
                    city,
                    COUNT(*) AS store_nights,
                    SUM(CASE WHEN night_orders = 0 THEN 1 ELSE 0 END) AS zero_order_store_nights,
                    SUM(store_night_cost_inr) AS fixed_store_cost
                FROM store_night_grid
                GROUP BY city
            ),
            night_agg AS (
                SELECT
                    city_clean AS city,
                    COUNT(*) AS night_orders,
                    SUM(gmv) AS night_gross_gmv,
                    SUM(refund_abs) AS night_refunds,
                    SUM(net_gmv) AS night_net_gmv,
                    SUM(discount) AS night_discounts,
                    SUM(delivery_fee) AS night_delivery_fees,
                    SUM(net_revenue_primary) AS night_net_revenue,
                    SUM(rider_cost_per_order) AS night_rider_cost,
                    SUM(packaging_cost) AS night_packaging_cost,
                    SUM(cm_var_primary) AS night_var_cm_primary,
                    SUM(cm_var_1p_full_refund) AS night_var_cm_1p,
                    AVG(CASE WHEN experiment_group = 'control' THEN cm_var_primary END) AS ctrl_var_cm_per_order,
                    AVG(CASE WHEN experiment_group = 'free_delivery' THEN cm_var_primary END) AS trt_var_cm_per_order
                FROM clean_delivered_orders
                WHERE since_launch = TRUE AND is_night = TRUE
                GROUP BY city_clean
            ),
            day_agg AS (
                SELECT
                    city_clean AS city,
                    COUNT(*) AS day_orders,
                    SUM(net_gmv) AS day_net_gmv,
                    SUM(cm_var_primary) AS day_total_cm_primary,
                    AVG(cm_var_primary) AS day_cm_per_order_primary
                FROM clean_delivered_orders
                WHERE since_launch = TRUE AND is_night = FALSE
                GROUP BY city_clean
            )
            SELECT
                n.city,
                n.night_orders,
                d.day_orders,
                g.store_nights,
                g.zero_order_store_nights,
                ROUND(1.0 * n.night_orders / g.store_nights, 2) AS orders_per_store_night,
                n.night_gross_gmv,
                n.night_refunds,
                n.night_net_gmv,
                d.day_net_gmv,
                n.night_net_gmv + d.day_net_gmv AS total_net_gmv_since_launch,
                n.night_discounts,
                n.night_delivery_fees,
                n.night_net_revenue,
                n.night_rider_cost,
                n.night_packaging_cost,
                g.fixed_store_cost,
                n.night_var_cm_primary,
                n.night_var_cm_primary - g.fixed_store_cost AS night_total_cm_primary,
                (n.night_var_cm_primary - g.fixed_store_cost) / n.night_orders AS night_cm_per_order_primary,
                n.night_var_cm_1p - g.fixed_store_cost AS night_total_cm_1p,
                (n.night_var_cm_1p - g.fixed_store_cost) / n.night_orders AS night_cm_per_order_1p,
                n.night_var_cm_primary / n.night_orders AS night_var_cm_per_order,
                2300.0 / (n.night_var_cm_primary / n.night_orders) AS breakeven_orders_blended,
                2300.0 / n.ctrl_var_cm_per_order AS breakeven_orders_at_25_fee,
                n.ctrl_var_cm_per_order,
                n.trt_var_cm_per_order,
                d.day_total_cm_primary,
                d.day_cm_per_order_primary
            FROM night_agg n
            JOIN grid g ON n.city = g.city
            JOIN day_agg d ON n.city = d.city
            ORDER BY total_net_gmv_since_launch DESC
            """
        ).fetchdf()
    finally:
        con.close()
    return df


def get_weekly_financial_trend() -> pd.DataFrame:
    """Return weekly orders, Net GMV, and CM/order across all 16 weeks by day_part."""
    con = get_connection(read_only=True)
    try:
        df = con.execute(
            """
            WITH wk AS (
                SELECT
                    week_num,
                    MIN(order_date_ist) AS week_start,
                    day_part,
                    COUNT(*) AS orders,
                    SUM(net_gmv) AS net_gmv,
                    SUM(cm_var_primary) AS var_cm_primary,
                    SUM(cm_var_1p_full_refund) AS var_cm_1p,
                    AVG(gmv) AS aov
                FROM clean_delivered_orders
                GROUP BY week_num, day_part
            )
            SELECT
                week_num,
                week_start,
                day_part,
                orders,
                net_gmv,
                aov,
                var_cm_primary,
                CASE WHEN day_part = 'Night' THEN 16 * 7 * 2300.0 ELSE 0.0 END AS fixed_store_cost,
                var_cm_primary - CASE WHEN day_part = 'Night' THEN 16 * 7 * 2300.0 ELSE 0.0 END AS total_cm_primary,
                (var_cm_primary - CASE WHEN day_part = 'Night' THEN 16 * 7 * 2300.0 ELSE 0.0 END) / orders AS cm_per_order_primary
            FROM wk
            ORDER BY week_num, day_part
            """
        ).fetchdf()
    finally:
        con.close()
    return df


def get_store_night_reconciliation() -> pd.DataFrame:
    """Return store-level night grid summary verifying zero-order inclusion and total cost."""
    con = get_connection(read_only=True)
    try:
        df = con.execute(
            """
            SELECT
                store_id,
                city,
                COUNT(*) AS store_nights,
                SUM(CASE WHEN night_orders = 0 THEN 1 ELSE 0 END) AS zero_order_nights,
                SUM(night_orders) AS total_night_orders,
                ROUND(AVG(night_orders), 2) AS avg_orders_per_night,
                MIN(night_orders) AS min_orders_night,
                MAX(night_orders) AS max_orders_night,
                SUM(store_night_cost_inr) AS fixed_store_cost_inr,
                SUM(cm_var_primary_sum) - SUM(store_night_cost_inr) AS total_cm_primary,
                ROUND((SUM(cm_var_primary_sum) - SUM(store_night_cost_inr)) / SUM(night_orders), 2) AS cm_per_order_primary,
                ROUND((SUM(cm_var_1p_sum) - SUM(store_night_cost_inr)) / SUM(night_orders), 2) AS cm_per_order_1p
            FROM store_night_grid
            GROUP BY store_id, city
            ORDER BY cm_per_order_primary DESC
            """
        ).fetchdf()
    finally:
        con.close()
    return df

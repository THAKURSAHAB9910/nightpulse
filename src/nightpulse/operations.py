"""Operations intelligence: hourly economics, SLA paradox, refunds, and store density."""

from __future__ import annotations

from typing import Any

import pandas as pd

from .financials import get_store_night_reconciliation
from .pipeline import get_connection


def get_operations_intelligence() -> dict[str, Any]:
    """Return hourly cost-to-serve, SLA vs actual latency, refund drivers, and store ops."""
    con = get_connection(read_only=True)
    try:
        hourly = con.execute(
            """
            SELECT
                o.order_hour AS hour,
                CASE WHEN o.order_hour IN (0, 1, 2, 3) THEN 'Night' ELSE 'Day' END AS day_part,
                COUNT(*) AS orders,
                ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_of_post_orders_pct,
                ROUND(AVG(o.gmv), 2) AS aov_gross,
                ROUND(AVG(o.rider_cost_per_order), 2) AS rider_cost_per_order,
                ROUND(AVG(o.delivered_minutes), 2) AS avg_delivery_minutes,
                ROUND(100.0 * AVG(CASE WHEN o.is_on_time THEN 1.0 ELSE 0.0 END), 2) AS on_time_pct,
                ROUND(100.0 * SUM(o.refund_abs) / SUM(o.gmv), 2) AS refund_rate_gmv_pct,
                ROUND(AVG(o.cm_var_primary), 2) AS var_cm_per_order_primary
            FROM clean_delivered_orders o
            WHERE o.since_launch = TRUE
            GROUP BY o.order_hour
            ORDER BY o.order_hour
            """
        ).fetchdf()

        sla_diagnostics = con.execute(
            """
            SELECT
                day_part,
                COUNT(*) AS orders,
                MIN(promised_minutes) AS promised_sla_min,
                ROUND(AVG(delivered_minutes), 2) AS mean_delivered_min,
                ROUND(QUANTILE_CONT(delivered_minutes, 0.5), 2) AS median_delivered_min,
                ROUND(QUANTILE_CONT(delivered_minutes, 0.9), 2) AS p90_delivered_min,
                ROUND(100.0 * AVG(CASE WHEN is_on_time THEN 1.0 ELSE 0.0 END), 2) AS sla_on_time_pct,
                ROUND(100.0 * AVG(CASE WHEN delivered_minutes <= 10 THEN 1.0 ELSE 0.0 END), 2) AS within_10_min_pct
            FROM clean_delivered_orders
            WHERE since_launch = TRUE
            GROUP BY day_part
            ORDER BY day_part DESC
            """
        ).fetchdf()

        refund_vs_timeliness = con.execute(
            """
            SELECT
                day_part,
                CASE WHEN is_on_time THEN 'On Time' ELSE 'Late' END AS timeliness,
                COUNT(*) AS orders,
                ROUND(100.0 * AVG(CASE WHEN is_refunded THEN 1.0 ELSE 0.0 END), 2) AS refund_order_incidence_pct,
                ROUND(100.0 * SUM(refund_abs) / SUM(gmv), 2) AS refund_rate_gmv_pct
            FROM clean_delivered_orders
            WHERE since_launch = TRUE
            GROUP BY day_part, timeliness
            ORDER BY day_part DESC, timeliness
            """
        ).fetchdf()

        dow_profile = con.execute(
            """
            SELECT
                order_dow,
                STRFTIME(order_date_ist, '%A') AS day_name,
                day_part,
                COUNT(*) AS orders,
                COUNT(DISTINCT order_date_ist) AS calendar_days,
                ROUND(1.0 * COUNT(*) / COUNT(DISTINCT order_date_ist), 1) AS orders_per_day,
                ROUND(AVG(gmv), 2) AS aov_gross,
                ROUND(100.0 * AVG(CASE WHEN is_on_time THEN 1.0 ELSE 0.0 END), 2) AS on_time_pct
            FROM clean_delivered_orders
            WHERE since_launch = TRUE
            GROUP BY order_dow, day_name, day_part
            ORDER BY order_dow, day_part DESC
            """
        ).fetchdf()

        cancellation_rates = con.execute(
            """
            SELECT
                CASE WHEN EXTRACT(HOUR FROM created_at_ist) IN (0,1,2,3) THEN 'Night' ELSE 'Day' END AS day_part,
                city_clean AS city,
                SUM(CASE WHEN status = 'DELIVERED' THEN 1 ELSE 0 END) AS delivered_orders,
                SUM(CASE WHEN status = 'CANCELLED' THEN 1 ELSE 0 END) AS cancelled_orders,
                ROUND(100.0 * SUM(CASE WHEN status = 'CANCELLED' THEN 1 ELSE 0 END) / COUNT(*), 2) AS cancellation_rate_pct
            FROM clean_orders_all_status
            WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
              AND status IN ('DELIVERED', 'CANCELLED')
            GROUP BY 1, 2
            ORDER BY 1 DESC, 5 DESC
            """
        ).fetchdf()
    finally:
        con.close()

    store_perf = get_store_night_reconciliation()
    return {
        "hourly_profile": hourly,
        "sla_diagnostics": sla_diagnostics,
        "refund_vs_timeliness": refund_vs_timeliness,
        "dow_profile": dow_profile,
        "cancellation_rates": cancellation_rates,
        "store_performance": store_perf,
    }

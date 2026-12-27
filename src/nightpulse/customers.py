"""Customer behaviour analysis: repeat engagement, frequency, segments, and cohorts."""

from __future__ import annotations

from typing import Any

import pandas as pd

from .pipeline import get_connection


def get_customer_analysis() -> dict[str, Any]:
    """Return customer segmentation, repeat frequency, and descriptive cohort metrics."""
    con = get_connection(read_only=True)
    try:
        segments = con.execute(
            """
            SELECT
                CASE
                    WHEN night_orders > 0 AND day_orders > 0 THEN 'Both Day & Night'
                    WHEN night_orders > 0 AND day_orders = 0 THEN 'Night Only'
                    WHEN night_orders = 0 AND day_orders > 0 THEN 'Day Only'
                    ELSE 'Inactive Since Launch'
                END AS customer_segment,
                COUNT(*) AS customers,
                ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM experiment_users), 2) AS pct_of_base,
                ROUND(AVG(pre_orders), 2) AS avg_pre_launch_orders,
                ROUND(AVG(day_orders), 2) AS avg_post_day_orders,
                ROUND(AVG(night_orders), 2) AS avg_post_night_orders
            FROM experiment_users
            GROUP BY 1
            ORDER BY customers DESC
            """
        ).fetchdf()

        freq_dist = con.execute(
            """
            WITH cust_n AS (
                SELECT customer_id, COUNT(*) AS night_orders
                FROM clean_delivered_orders
                WHERE since_launch = TRUE AND is_night = TRUE
                GROUP BY customer_id
            )
            SELECT
                night_orders AS order_count_bucket,
                COUNT(*) AS customers,
                SUM(night_orders) AS total_orders,
                ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_night_customers
            FROM cust_n
            GROUP BY night_orders
            ORDER BY night_orders
            """
        ).fetchdf()

        repeat_by_city_and_arm = con.execute(
            """
            WITH cust_n AS (
                SELECT
                    customer_id,
                    city_clean AS city,
                    experiment_group,
                    COUNT(*) AS night_orders,
                    AVG(gmv) AS avg_aov
                FROM clean_delivered_orders
                WHERE since_launch = TRUE AND is_night = TRUE
                GROUP BY customer_id, city_clean, experiment_group
            )
            SELECT
                city,
                experiment_group,
                COUNT(*) AS active_night_customers,
                SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END) AS repeat_customers,
                ROUND(100.0 * AVG(CASE WHEN night_orders >= 2 THEN 1.0 ELSE 0.0 END), 2) AS repeat_rate_pct,
                ROUND(AVG(night_orders), 3) AS avg_night_orders_if_active,
                ROUND(AVG(avg_aov), 2) AS avg_customer_night_aov
            FROM cust_n
            GROUP BY city, experiment_group
            ORDER BY city, experiment_group
            """
        ).fetchdf()

        new_vs_repeat_orders = con.execute(
            """
            WITH ranked AS (
                SELECT
                    order_id,
                    customer_id,
                    gmv,
                    discount,
                    promo_code,
                    refund_abs,
                    ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY created_at_ist) AS nth_night_order
                FROM clean_delivered_orders
                WHERE since_launch = TRUE AND is_night = TRUE
            )
            SELECT
                CASE WHEN nth_night_order = 1 THEN '1st Night Order (New to Night)' ELSE '2nd+ Night Order (Repeat)' END AS order_stage,
                COUNT(*) AS orders,
                ROUND(AVG(gmv), 2) AS aov_gross,
                ROUND(AVG(discount), 2) AS avg_discount,
                ROUND(100.0 * AVG(CASE WHEN promo_code = 'NIGHT15' THEN 1.0 ELSE 0.0 END), 2) AS promo_usage_pct,
                ROUND(100.0 * SUM(refund_abs) / SUM(gmv), 2) AS refund_rate_pct
            FROM ranked
            GROUP BY 1
            ORDER BY 1
            """
        ).fetchdf()

        pre_adoption = con.execute(
            """
            SELECT
                CASE
                    WHEN pre_orders = 0 THEN '0 Pre-Launch Orders'
                    WHEN pre_orders BETWEEN 1 AND 2 THEN '1–2 Pre-Launch Orders'
                    WHEN pre_orders BETWEEN 3 AND 5 THEN '3–5 Pre-Launch Orders'
                    ELSE '6+ Pre-Launch Orders'
                END AS pre_launch_tier,
                COUNT(*) AS users,
                SUM(any_night_order) AS night_adopters,
                ROUND(100.0 * AVG(any_night_order), 2) AS night_adoption_pct,
                ROUND(AVG(night_orders), 3) AS night_orders_per_user
            FROM experiment_users
            GROUP BY 1
            ORDER BY night_adoption_pct
            """
        ).fetchdf()
    finally:
        con.close()

    total_active_night = int(freq_dist["customers"].sum())
    repeat_night = int(freq_dist.loc[freq_dist["order_count_bucket"] >= 2, "customers"].sum())

    return {
        "active_night_customers": total_active_night,
        "repeat_night_customers": repeat_night,
        "night_repeat_rate_pct": 100.0 * repeat_night / total_active_night,
        "segments": segments,
        "frequency_distribution": freq_dist,
        "repeat_by_city_and_arm": repeat_by_city_and_arm,
        "new_vs_repeat_orders": new_vs_repeat_orders,
        "pre_launch_adoption": pre_adoption,
    }

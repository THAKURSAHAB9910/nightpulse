-- NightPulse Reproducible SQL Answers for the 12 Zippto Challenge Questions
-- Every query runs directly against the DuckDB tables created by sql/01_clean_pipeline.sql.

-- [Q1] Cleaned delivered orders across all 16 weeks
SELECT
    COUNT(*) AS cleaned_delivered_orders
FROM clean_delivered_orders;

-- [Q2] Net GMV (GMV minus refunds) by city since launch, ranked
SELECT
    RANK() OVER (ORDER BY SUM(net_gmv) DESC) AS city_rank,
    city_clean AS city,
    COUNT(*) AS delivered_orders,
    ROUND(SUM(gmv), 2) AS gross_gmv_inr,
    ROUND(SUM(refund_abs), 2) AS refunded_gmv_inr,
    ROUND(SUM(net_gmv), 2) AS net_gmv_inr
FROM clean_delivered_orders
WHERE since_launch = TRUE
GROUP BY city_clean
ORDER BY net_gmv_inr DESC;

-- [Q3] Night order share since launch (%)
SELECT
    SUM(CASE WHEN is_night THEN 1 ELSE 0 END) AS night_orders,
    COUNT(*) AS total_orders_since_launch,
    ROUND(100.0 * SUM(CASE WHEN is_night THEN 1 ELSE 0 END) / COUNT(*), 4) AS night_order_share_pct
FROM clean_delivered_orders
WHERE since_launch = TRUE;

-- [Q4] Night and day average order value (GMV) since launch
SELECT
    day_part,
    COUNT(*) AS orders,
    ROUND(AVG(gmv), 2) AS aov_gross_gmv_inr,
    ROUND(AVG(net_gmv), 2) AS aov_net_gmv_inr
FROM clean_delivered_orders
WHERE since_launch = TRUE
GROUP BY day_part
ORDER BY day_part DESC;

-- [Q5] Night and day on-time delivery percentages since launch
SELECT
    day_part,
    SUM(CASE WHEN is_on_time THEN 1 ELSE 0 END) AS on_time_orders,
    COUNT(*) AS total_orders,
    ROUND(100.0 * AVG(CASE WHEN is_on_time THEN 1.0 ELSE 0.0 END), 4) AS on_time_pct
FROM clean_delivered_orders
WHERE since_launch = TRUE
GROUP BY day_part
ORDER BY day_part DESC;

-- [Q6] Night and day contribution margin per order since launch (including zero-order store-nights)
WITH store_fixed AS (
    SELECT SUM(store_night_cost_inr) AS total_night_store_cost
    FROM store_night_grid
)
SELECT
    d.day_part,
    COUNT(*) AS orders,
    ROUND(AVG(d.net_revenue_primary), 2) AS net_revenue_per_order_primary,
    ROUND(AVG(d.rider_cost_per_order), 2) AS rider_cost_per_order,
    ROUND(AVG(d.packaging_cost), 2) AS packaging_per_order,
    ROUND(CASE WHEN d.day_part = 'Night' THEN sf.total_night_store_cost / COUNT(*) ELSE 0.0 END, 2) AS night_store_cost_per_order,
    ROUND(
        (SUM(d.cm_var_primary) - CASE WHEN d.day_part = 'Night' THEN sf.total_night_store_cost ELSE 0.0 END) / COUNT(*),
        2
    ) AS cm_per_order_primary,
    ROUND(
        (SUM(d.cm_var_1p_full_refund) - CASE WHEN d.day_part = 'Night' THEN sf.total_night_store_cost ELSE 0.0 END) / COUNT(*),
        2
    ) AS cm_per_order_1p_sensitivity,
    ROUND(
        (SUM(d.cm_var_ex_refund) - CASE WHEN d.day_part = 'Night' THEN sf.total_night_store_cost ELSE 0.0 END) / COUNT(*),
        2
    ) AS cm_per_order_ex_refund
FROM clean_delivered_orders d
CROSS JOIN store_fixed sf
WHERE d.since_launch = TRUE
GROUP BY d.day_part, sf.total_night_store_cost
ORDER BY d.day_part DESC;

-- [Q7] City with the most negative contribution margin per night order
WITH city_store_fixed AS (
    SELECT
        city,
        COUNT(*) AS store_nights,
        SUM(CASE WHEN night_orders = 0 THEN 1 ELSE 0 END) AS zero_order_store_nights,
        SUM(store_night_cost_inr) AS fixed_store_cost_inr
    FROM store_night_grid
    GROUP BY city
)
SELECT
    d.city_clean AS city,
    COUNT(*) AS night_orders,
    csf.store_nights,
    csf.zero_order_store_nights,
    ROUND((SUM(d.cm_var_primary) - csf.fixed_store_cost_inr) / COUNT(*), 2) AS night_cm_per_order_primary,
    ROUND((SUM(d.cm_var_1p_full_refund) - csf.fixed_store_cost_inr) / COUNT(*), 2) AS night_cm_per_order_1p_sensitivity,
    ROUND((SUM(d.cm_var_ex_refund) - csf.fixed_store_cost_inr) / COUNT(*), 2) AS night_cm_per_order_ex_refund
FROM clean_delivered_orders d
JOIN city_store_fixed csf ON d.city_clean = csf.city
WHERE d.since_launch = TRUE AND d.is_night = TRUE
GROUP BY d.city_clean, csf.store_nights, csf.zero_order_store_nights, csf.fixed_store_cost_inr
ORDER BY night_cm_per_order_primary ASC;

-- [Q8] Night repeat customer rate since launch (% with >= 2 night orders among >= 1)
WITH cust_night AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM clean_delivered_orders
    WHERE since_launch = TRUE AND is_night = TRUE
    GROUP BY customer_id
)
SELECT
    SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END) AS repeat_night_customers,
    COUNT(*) AS active_night_customers,
    ROUND(100.0 * SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END) / COUNT(*), 4) AS night_repeat_rate_pct
FROM cust_night;

-- [Q9] Night and day refund rates (refunded GMV as % of GMV) since launch
SELECT
    day_part,
    ROUND(SUM(refund_abs), 2) AS refunded_gmv_inr,
    ROUND(SUM(gmv), 2) AS gross_gmv_inr,
    ROUND(100.0 * SUM(refund_abs) / SUM(gmv), 4) AS refund_rate_gmv_pct,
    ROUND(100.0 * AVG(CASE WHEN is_refunded THEN 1.0 ELSE 0.0 END), 4) AS refund_order_incidence_pct
FROM clean_delivered_orders
WHERE since_launch = TRUE
GROUP BY day_part
ORDER BY day_part DESC;

-- [Q10] Duplicate order rows removed
SELECT
    duplicate_order_id_rows_removed,
    (SELECT COUNT(*) FROM raw_orders) AS raw_rows,
    (SELECT COUNT(DISTINCT order_id) FROM raw_orders) AS unique_order_ids
FROM cleaning_audit_log;

-- [Q11] Raw rows with timestamps stamped in UTC
SELECT
    raw_utc_rows,
    raw_rows,
    ROUND(100.0 * raw_utc_rows / raw_rows, 4) AS utc_share_pct
FROM cleaning_audit_log;

-- [Q12] Experiment: night orders per assigned user (free_delivery vs control) and % lift
WITH grp AS (
    SELECT
        experiment_group,
        COUNT(*) AS assigned_users,
        SUM(night_orders) AS total_night_orders,
        AVG(night_orders) AS night_orders_per_user,
        STDDEV_SAMP(night_orders) AS night_orders_std
    FROM experiment_users
    GROUP BY experiment_group
)
SELECT
    t.assigned_users AS free_delivery_users,
    t.total_night_orders AS free_delivery_night_orders,
    ROUND(t.night_orders_per_user, 6) AS free_delivery_orders_per_user,
    c.assigned_users AS control_users,
    c.total_night_orders AS control_night_orders,
    ROUND(c.night_orders_per_user, 6) AS control_orders_per_user,
    ROUND(t.night_orders_per_user - c.night_orders_per_user, 6) AS absolute_lift,
    ROUND(100.0 * (t.night_orders_per_user / c.night_orders_per_user - 1.0), 6) AS relative_lift_pct
FROM grp t
JOIN grp c ON t.experiment_group = 'free_delivery' AND c.experiment_group = 'control';

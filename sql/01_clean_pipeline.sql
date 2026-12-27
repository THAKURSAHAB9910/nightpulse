-- NightPulse Reproducible Data Cleaning & Warehouse Pipeline (DuckDB SQL)
-- Separates raw immutable tables from standardized, deduplicated, and enriched analytical tables.

CREATE OR REPLACE TABLE raw_orders AS
SELECT
    ROW_NUMBER() OVER () AS raw_row_num,
    CAST(order_id AS VARCHAR) AS order_id,
    CAST(customer_id AS VARCHAR) AS customer_id,
    CAST(store_id AS VARCHAR) AS store_id,
    CAST(rider_id AS VARCHAR) AS rider_id,
    CAST(city AS VARCHAR) AS city_raw,
    CAST(created_at AS VARCHAR) AS created_at_raw,
    CAST(source_system AS VARCHAR) AS source_system,
    CAST(status AS VARCHAR) AS status,
    CAST(gmv AS DOUBLE) AS gmv,
    CAST(discount AS DOUBLE) AS discount,
    CAST(delivery_fee AS DOUBLE) AS delivery_fee,
    NULLIF(TRIM(CAST(promo_code AS VARCHAR)), '') AS promo_code,
    CAST(promised_minutes AS INTEGER) AS promised_minutes,
    TRY_CAST(NULLIF(TRIM(CAST(delivered_minutes AS VARCHAR)), '') AS DOUBLE) AS delivered_minutes,
    LOWER(TRIM(CAST(is_test AS VARCHAR))) = 'true' AS is_test
FROM read_csv('{{RAW_DIR}}/orders.csv', all_varchar=true, header=true);

CREATE OR REPLACE TABLE raw_customers AS
SELECT
    CAST(customer_id AS VARCHAR) AS customer_id,
    CAST(city AS VARCHAR) AS city,
    CAST(signup_date AS DATE) AS signup_date
FROM read_csv('{{RAW_DIR}}/customers.csv', header=true, auto_detect=true);

CREATE OR REPLACE TABLE raw_stores AS
SELECT
    CAST(store_id AS VARCHAR) AS store_id,
    CAST(city AS VARCHAR) AS city,
    CAST(night_enabled AS BOOLEAN) AS night_enabled
FROM read_csv('{{RAW_DIR}}/stores.csv', header=true, auto_detect=true);

CREATE OR REPLACE TABLE raw_riders AS
SELECT
    CAST(rider_id AS VARCHAR) AS rider_id,
    CAST(city AS VARCHAR) AS city
FROM read_csv('{{RAW_DIR}}/riders.csv', header=true, auto_detect=true);

CREATE OR REPLACE TABLE raw_experiment_assignment AS
SELECT
    CAST(customer_id AS VARCHAR) AS customer_id,
    CAST(experiment_group AS VARCHAR) AS experiment_group,
    CAST(assigned_at AS DATE) AS assigned_at
FROM read_csv('{{RAW_DIR}}/experiment_assignment.csv', header=true, auto_detect=true);

CREATE OR REPLACE TABLE raw_cost_rider_by_hour AS
SELECT
    CAST(hour AS INTEGER) AS hour,
    CAST(rider_cost_per_order AS DOUBLE) AS rider_cost_per_order
FROM read_csv('{{RAW_DIR}}/cost_rider_by_hour.csv', header=true, auto_detect=true);

CREATE OR REPLACE TABLE cost_parameters AS
SELECT
    {{GROSS_MARGIN}}::DOUBLE AS gross_margin_on_goods,
    {{PACKAGING_COST}}::DOUBLE AS packaging_cost_per_order,
    {{NIGHT_STORE_COST}}::DOUBLE AS night_store_cost_per_store_per_night_inr;

-- Step 1: Standardize timestamps (UTC legacy_pos -> IST +05:30) and canonicalize city spellings
CREATE OR REPLACE TABLE staged_orders AS
SELECT
    raw_row_num,
    order_id,
    customer_id,
    store_id,
    rider_id,
    city_raw,
    CASE LOWER(TRIM(city_raw))
        WHEN 'bengaluru' THEN 'Bengaluru'
        WHEN 'bangalore' THEN 'Bengaluru'
        WHEN 'blr' THEN 'Bengaluru'
        WHEN 'mumbai' THEN 'Mumbai'
        WHEN 'bombay' THEN 'Mumbai'
        WHEN 'gurugram' THEN 'Gurugram'
        WHEN 'gurgaon' THEN 'Gurugram'
        WHEN 'hyderabad' THEN 'Hyderabad'
        WHEN 'hyd' THEN 'Hyderabad'
        ELSE NULL
    END AS city_clean,
    created_at_raw,
    source_system,
    (source_system = 'legacy_pos' OR RIGHT(TRIM(created_at_raw), 1) = 'Z') AS is_utc_raw,
    CASE
        WHEN source_system = 'legacy_pos'
            THEN strptime(created_at_raw, '%Y-%m-%dT%H:%M:%SZ')::TIMESTAMP + INTERVAL '330 minutes'
        ELSE strptime(created_at_raw, '%Y-%m-%d %H:%M:%S')::TIMESTAMP
    END AS created_at_ist,
    status,
    gmv,
    discount,
    delivery_fee,
    promo_code,
    promised_minutes,
    delivered_minutes,
    is_test
FROM raw_orders;

-- Step 2: Deduplicate on order_id after timestamp and city normalization
CREATE OR REPLACE TABLE dedup_orders AS
SELECT * EXCLUDE (rn)
FROM (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY order_id
            ORDER BY CASE WHEN source_system = 'app' THEN 0 ELSE 1 END, raw_row_num
        ) AS rn
    FROM staged_orders
) t
WHERE rn = 1;

-- Step 3: Exclude test orders (retained separately in clean_test_orders for auditability)
CREATE OR REPLACE TABLE clean_test_orders AS
SELECT * FROM dedup_orders WHERE is_test = TRUE;

CREATE OR REPLACE TABLE clean_orders_all_status AS
SELECT * FROM dedup_orders WHERE is_test = FALSE;

-- Step 4: Separate and link refunds (-R rows) back to parent DELIVERED order_id
CREATE OR REPLACE TABLE clean_refunds AS
SELECT
    r.order_id AS refund_order_id,
    REGEXP_REPLACE(r.order_id, '-R$', '') AS parent_order_id,
    r.customer_id,
    r.store_id,
    r.rider_id,
    r.city_clean,
    r.created_at_ist AS refund_created_at_ist,
    r.gmv AS refund_gmv,
    -r.gmv AS refund_abs,
    p.created_at_ist AS parent_created_at_ist,
    (p.created_at_ist >= TIMESTAMP '2026-09-28 00:00:00') AS parent_since_launch,
    (EXTRACT(HOUR FROM p.created_at_ist) IN (0, 1, 2, 3)) AS parent_is_night
FROM clean_orders_all_status r
LEFT JOIN clean_orders_all_status p
    ON REGEXP_REPLACE(r.order_id, '-R$', '') = p.order_id
WHERE r.status = 'REFUNDED';

-- Step 5: Materialize cleaned DELIVERED orders enriched with refunds, time segments, dimensions & unit economics
CREATE OR REPLACE TABLE clean_delivered_orders AS
WITH refund_by_parent AS (
    SELECT
        parent_order_id,
        SUM(refund_gmv) AS refund_gmv,
        SUM(refund_abs) AS refund_abs,
        COUNT(*) AS refund_row_count,
        MIN(refund_created_at_ist) AS refund_created_at_ist
    FROM clean_refunds
    GROUP BY 1
)
SELECT
    o.order_id,
    o.customer_id,
    o.store_id,
    o.rider_id,
    o.city_clean,
    o.created_at_ist,
    CAST(o.created_at_ist AS DATE) AS order_date_ist,
    EXTRACT(HOUR FROM o.created_at_ist)::INTEGER AS order_hour,
    EXTRACT(DOW FROM o.created_at_ist)::INTEGER AS order_dow,
    (DATEDIFF('day', DATE '2026-08-03', CAST(o.created_at_ist AS DATE)) // 7 + 1)::INTEGER AS week_num,
    (o.created_at_ist >= TIMESTAMP '2026-09-28 00:00:00') AS since_launch,
    (EXTRACT(HOUR FROM o.created_at_ist) IN (0, 1, 2, 3)) AS is_night,
    CASE WHEN EXTRACT(HOUR FROM o.created_at_ist) IN (0, 1, 2, 3) THEN 'Night' ELSE 'Day' END AS day_part,
    o.source_system,
    o.gmv,
    o.discount,
    o.delivery_fee,
    o.promo_code,
    o.promised_minutes,
    o.delivered_minutes,
    (o.delivered_minutes <= o.promised_minutes) AS is_on_time,
    COALESCE(rf.refund_abs, 0.0) AS refund_abs,
    COALESCE(rf.refund_gmv, 0.0) AS refund_gmv,
    (COALESCE(rf.refund_abs, 0.0) > 0) AS is_refunded,
    rf.refund_created_at_ist,
    (o.gmv - COALESCE(rf.refund_abs, 0.0)) AS net_gmv,
    s.night_enabled,
    e.experiment_group,
    c.signup_date,
    rc.rider_cost_per_order,
    cp.packaging_cost_per_order AS packaging_cost,
    -- Primary Net Revenue (Net-GMV commission basis: 22% of (GMV - Refund - Discount) + Delivery Fee)
    cp.gross_margin_on_goods * (o.gmv - COALESCE(rf.refund_abs, 0.0) - o.discount) + o.delivery_fee AS net_revenue_primary,
    -- Ex-refund Net Revenue (used as base for 1P unrecovered loss sensitivity and ex-refund benchmark)
    cp.gross_margin_on_goods * (o.gmv - o.discount) + o.delivery_fee AS net_revenue_ex_refund,
    -- Variable Contribution Margins (before fixed night store cost)
    (cp.gross_margin_on_goods * (o.gmv - COALESCE(rf.refund_abs, 0.0) - o.discount) + o.delivery_fee)
        - rc.rider_cost_per_order - cp.packaging_cost_per_order AS cm_var_primary,
    (cp.gross_margin_on_goods * (o.gmv - o.discount) + o.delivery_fee)
        - COALESCE(rf.refund_abs, 0.0) - rc.rider_cost_per_order - cp.packaging_cost_per_order AS cm_var_1p_full_refund,
    (cp.gross_margin_on_goods * (o.gmv - o.discount) + o.delivery_fee)
        - rc.rider_cost_per_order - cp.packaging_cost_per_order AS cm_var_ex_refund
FROM clean_orders_all_status o
LEFT JOIN refund_by_parent rf ON o.order_id = rf.parent_order_id
JOIN raw_stores s ON o.store_id = s.store_id
JOIN raw_experiment_assignment e ON o.customer_id = e.customer_id
JOIN raw_customers c ON o.customer_id = c.customer_id
JOIN raw_cost_rider_by_hour rc ON EXTRACT(HOUR FROM o.created_at_ist)::INTEGER = rc.hour
CROSS JOIN cost_parameters cp
WHERE o.status = 'DELIVERED';

-- Step 6: Store-night grid across ALL night-enabled stores and ALL calendar nights since launch
-- Guarantees zero-order store-nights are always included in fixed store cost denominators.
CREATE OR REPLACE TABLE store_night_grid AS
WITH post_launch_dates AS (
    SELECT CAST(gs AS DATE) AS night_date
    FROM generate_series(
        DATE '2026-09-28',
        (SELECT MAX(order_date_ist) FROM clean_delivered_orders),
        INTERVAL '1 day'
    ) AS t(gs)
),
night_orders_agg AS (
    SELECT
        store_id,
        order_date_ist AS night_date,
        COUNT(*)::INTEGER AS night_orders,
        SUM(gmv) AS gross_gmv,
        SUM(net_gmv) AS net_gmv,
        SUM(refund_abs) AS refund_abs,
        SUM(cm_var_primary) AS cm_var_primary_sum,
        SUM(cm_var_1p_full_refund) AS cm_var_1p_sum
    FROM clean_delivered_orders
    WHERE since_launch = TRUE AND is_night = TRUE
    GROUP BY 1, 2
)
SELECT
    s.store_id,
    s.city,
    d.night_date,
    cp.night_store_cost_per_store_per_night_inr AS store_night_cost_inr,
    COALESCE(n.night_orders, 0) AS night_orders,
    COALESCE(n.gross_gmv, 0.0) AS gross_gmv,
    COALESCE(n.net_gmv, 0.0) AS net_gmv,
    COALESCE(n.refund_abs, 0.0) AS refund_abs,
    COALESCE(n.cm_var_primary_sum, 0.0) AS cm_var_primary_sum,
    COALESCE(n.cm_var_1p_sum, 0.0) AS cm_var_1p_sum
FROM raw_stores s
CROSS JOIN post_launch_dates d
CROSS JOIN cost_parameters cp
LEFT JOIN night_orders_agg n
    ON s.store_id = n.store_id AND d.night_date = n.night_date
WHERE s.night_enabled = TRUE;

-- Step 7: Experiment Intention-to-Treat (ITT) user-level table preserving all 42,000 assigned users
CREATE OR REPLACE TABLE experiment_users AS
WITH user_orders AS (
    SELECT
        customer_id,
        SUM(CASE WHEN since_launch = FALSE THEN 1 ELSE 0 END)::INTEGER AS pre_orders,
        SUM(CASE WHEN since_launch = FALSE THEN gmv ELSE 0.0 END) AS pre_gmv,
        SUM(CASE WHEN since_launch = TRUE AND is_night = TRUE THEN 1 ELSE 0 END)::INTEGER AS night_orders,
        SUM(CASE WHEN since_launch = TRUE AND is_night = FALSE THEN 1 ELSE 0 END)::INTEGER AS day_orders,
        SUM(CASE WHEN since_launch = TRUE THEN 1 ELSE 0 END)::INTEGER AS total_post_orders,
        SUM(CASE WHEN since_launch = TRUE AND is_night = TRUE THEN gmv ELSE 0.0 END) AS night_gmv,
        SUM(CASE WHEN since_launch = TRUE AND is_night = TRUE THEN net_gmv ELSE 0.0 END) AS night_net_gmv,
        SUM(CASE WHEN since_launch = TRUE AND is_night = TRUE THEN cm_var_primary ELSE 0.0 END) AS night_var_cm_primary,
        SUM(CASE WHEN since_launch = TRUE AND is_night = TRUE THEN cm_var_1p_full_refund ELSE 0.0 END) AS night_var_cm_1p
    FROM clean_delivered_orders
    GROUP BY 1
)
SELECT
    e.customer_id,
    e.experiment_group,
    e.assigned_at,
    c.city,
    c.signup_date,
    COALESCE(u.pre_orders, 0) AS pre_orders,
    COALESCE(u.pre_gmv, 0.0) AS pre_gmv,
    COALESCE(u.night_orders, 0) AS night_orders,
    COALESCE(u.day_orders, 0) AS day_orders,
    COALESCE(u.total_post_orders, 0) AS total_post_orders,
    (COALESCE(u.night_orders, 0) > 0)::INTEGER AS any_night_order,
    (COALESCE(u.night_orders, 0) >= 2)::INTEGER AS repeat_night_order,
    COALESCE(u.night_gmv, 0.0) AS night_gmv,
    COALESCE(u.night_net_gmv, 0.0) AS night_net_gmv,
    COALESCE(u.night_var_cm_primary, 0.0) AS night_var_cm_primary,
    COALESCE(u.night_var_cm_1p, 0.0) AS night_var_cm_1p
FROM raw_experiment_assignment e
JOIN raw_customers c ON e.customer_id = c.customer_id
LEFT JOIN user_orders u ON e.customer_id = u.customer_id;

-- Step 8: Machine-verifiable cleaning audit log
CREATE OR REPLACE TABLE cleaning_audit_log AS
SELECT
    (SELECT COUNT(*) FROM raw_orders)::BIGINT AS raw_rows,
    (SELECT COUNT(*) FROM staged_orders WHERE is_utc_raw = TRUE)::BIGINT AS raw_utc_rows,
    (SELECT COUNT(*) FROM staged_orders WHERE city_raw != city_clean)::BIGINT AS city_variants_standardized,
    (SELECT COUNT(*) - COUNT(DISTINCT order_id) FROM raw_orders)::BIGINT AS duplicate_order_id_rows_removed,
    (SELECT COUNT(*) FROM dedup_orders WHERE is_test = TRUE)::BIGINT AS test_orders_removed_dedup,
    (SELECT COUNT(*) FROM raw_orders WHERE is_test = TRUE)::BIGINT AS test_rows_raw,
    (SELECT COUNT(*) FROM clean_orders_all_status WHERE status = 'CANCELLED')::BIGINT AS cancelled_orders_clean,
    (SELECT COUNT(*) FROM clean_refunds)::BIGINT AS refunded_rows_linked,
    (SELECT COUNT(*) FROM clean_delivered_orders)::BIGINT AS clean_delivered_orders_16w;

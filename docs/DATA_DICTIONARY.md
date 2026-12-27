# NightPulse — Data Dictionary

This dictionary documents every source table in `data/raw/extracted/` and every cleaned analytical table/view materialized in `data/warehouse/nightpulse.duckdb` and `data/cleaned/`.

---

## 1. Raw Source Tables

### 1.1 `orders.csv` (340,249 raw rows)
| Column | Raw Type | Nullable / Empty | Description & Observed Domain |
|---|---|---|---|
| `order_id` | string | No | Transaction identifier (`O0000001`..`O0326xxx`, test `Txxxxxxx`, refund `Oxxxxxxx-R`). Contains `3,702` duplicate IDs across `340,249` raw rows. |
| `customer_id` | string | No | Customer key (`C000000`–`C041999`, or `C_TEST_QA` on all `917` raw test rows). |
| `store_id` | string | No | Dark store key (`SBEN00`–`SBEN06`, `SMUM00`–`SMUM06`, `SGUR00`–`SGUR06`, `SHYD00`–`SHYD06`). |
| `rider_id` | string | No | Rider key (`RBEN000`–`RHYD059`). |
| `city` | string | No | City string containing 13 raw variants/aliases and trailing whitespace (e.g., `bengaluru `, `Bangalore`, `BLR`, `Bombay`, `mumbai`, `Gurgaon`, `gurugram`, `Hyd`, `hyderabad`). |
| `created_at` | string | No | Timestamp string. `app` rows (`238,025`) use IST `YYYY-MM-DD HH:MM:SS`; `legacy_pos` rows (`102,224`) use UTC `YYYY-MM-DDTHH:MM:SSZ`. |
| `source_system` | string | No | Ingestion source: `app` (`238,025`) or `legacy_pos` (`102,224`). |
| `status` | string | No | `DELIVERED` (`321,328`), `REFUNDED` (`10,128`), `CANCELLED` (`8,793`). |
| `gmv` | float | No | Gross Merchandise Value (INR). Positive on `DELIVERED`/`CANCELLED` (`1.00` on test rows, up to `4,088.40`); negative on `REFUNDED` (`-3,166.67` to `-20.xx`). |
| `discount` | float | No | Promo discount (INR). `0.0` when `promo_code` empty; otherwise `round(min(0.15 * gmv, 75.0), 2)` on all non-test orders. |
| `delivery_fee` | float | No | Delivery fee charged to customer (INR): `15.0` (day), `25.0` (night control), `0.0` (night `free_delivery` or `REFUNDED` rows). |
| `promo_code` | string | Yes (`280,899` empty) | Empty, `SAVE15` (`53,726` raw, day + test), or `NIGHT15` (`5,624` raw, post-launch night). |
| `promised_minutes` | int | No | Promised SLA minutes: `10` (day `06:00–23:59 IST` & refunds/cancelled day), `15` (night `00:00–03:59 IST` post-launch). |
| `delivered_minutes` | float | Yes (`18,921` empty) | Actual delivery duration in minutes (`4.0`–`27.0` on `DELIVERED`; always empty on `CANCELLED` and `REFUNDED`). |
| `is_test` | bool/str | No | `False` (`339,332` raw) or `True` (`917` raw). |

### 1.2 `customers.csv` (42,000 rows)
| Column | Type | Description |
|---|---|---|
| `customer_id` | string (PK) | Unique customer ID (`C000000`–`C041999`). |
| `city` | string | Canonical home city (`Bengaluru`, `Mumbai`, `Gurugram`, `Hyderabad`). |
| `signup_date` | date | Customer registration date (`2025-06-30` to `2026-08-03`). |

### 1.3 `stores.csv` (28 rows)
| Column | Type | Description |
|---|---|---|
| `store_id` | string (PK) | Unique store ID (7 stores per city: `00`–`06`). |
| `city` | string | Canonical city (`Bengaluru`, `Mumbai`, `Gurugram`, `Hyderabad`). |
| `night_enabled` | boolean | `True` for 16 stores (`00`–`03` per city), `False` for 12 stores (`04`–`06` per city). |

### 1.4 `riders.csv` (240 rows)
| Column | Type | Description |
|---|---|---|
| `rider_id` | string (PK) | Unique rider ID (`60` riders per city). |
| `city` | string | Canonical city. |

### 1.5 `experiment_assignment.csv` (42,000 rows)
| Column | Type | Description |
|---|---|---|
| `customer_id` | string (PK/FK) | 1-to-1 match with `customers.csv`. |
| `experiment_group` | string | `free_delivery` (`21,098` users) or `control` (`20,902` users). |
| `assigned_at` | date | Assignment date (`2026-09-28` for all `42,000` users). |

### 1.6 `cost_rider_by_hour.csv` (24 rows)
| Column | Type | Description |
|---|---|---|
| `hour` | int (PK) | Hour of day IST (`0`–`23`). |
| `rider_cost_per_order` | float | INR per order: `₹58.0` (`00:00–03:59`), `₹42.0` (`04:00–05:59`, `22:00–23:59`), `₹34.0` (`06:00–21:59`). |

### 1.7 `cost_sheet.json`
| Key | Value | Description |
|---|---|---|
| `gross_margin_on_goods` | `0.22` | 22% margin/take-rate on `(GMV - discount)` (and Net GMV after refunds). |
| `packaging_cost_per_order` | `7.0` | ₹7.00 per delivered order. |
| `night_store_cost_per_store_per_night_inr` | `2300.0` | ₹2,300.00 per night-enabled store per calendar night since `2026-09-28`. |

---

## 2. Cleaned Analytical Tables (`nightpulse.duckdb`)

| Table / View | Grain | Rows | Description |
|---|---|---|---|
| `clean_orders_all_status` | 1 row per deduplicated non-test `order_id` | `335,647` | Normalized IST timestamps, canonical cities, exact & cross-system duplicates removed, test rows excluded. |
| `clean_delivered_orders` | 1 row per clean `DELIVERED` order | `316,981` | Enriched with linked refund (`refund_abs`, `is_refunded`), `is_night`, `since_launch`, `on_time`, `rider_cost_per_order`, `experiment_group`, `night_enabled`, and unit-economic fields (`net_gmv`, `net_revenue_primary`, `cm_var_primary`, `cm_var_1p`). |
| `clean_refunds` | 1 row per clean `REFUNDED` row | `10,005` | Linked to `parent_order_id`, preserving both `refund_created_at_ist` and `parent_created_at_ist`. |
| `store_night_grid` | 1 row per `(night_enabled store, post_launch night)` | `896` | Full `16 stores × 56 nights` grid including zero-order protection, actual order counts, and `₹2,300` fixed cost allocation. |
| `experiment_users` | 1 row per assigned user (`experiment_assignment.csv`) | `42,000` | Preserves all zero-order users; includes pre-launch baseline, post-launch night/day/total orders, GMV, and variable contribution metrics. |
| `cleaning_audit_log` | Pipeline stage counts | — | Machine-verifiable reconciliation log of every raw -> cleaned transition. |

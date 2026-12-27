# NightPulse — Data Quality Report

This report audits every anomaly, formatting inconsistency, duplicate, test artifact, and referential integrity check across the raw Zippto Night Owl v1.1 dataset (`340,249` rows in `orders.csv` plus 4 dimension tables and 2 cost tables).

---

## 1. Row Reconciliation Funnel (`orders.csv`)

| Pipeline Stage | Rows Removed | Rows Remaining | Audit Notes |
|---|---:|---:|---|
| **Raw `orders.csv`** | — | **340,249** | Complete raw ingestion (`app`: 238,025; `legacy_pos`: 102,224). |
| Deduplicate on `order_id` (`normalized IST + canonical city`) | -3,702 | **336,547** | `1,133` exact string duplicates + `2,569` cross-system / spelling duplicates (`1,547` `app+legacy_pos`, `1,022` city-alias duplicates). `0` normalized field conflicts. |
| Remove test records (`is_test = True`) | -900 | **335,647** | `917` raw test rows (`17` duplicated test rows already removed above). Exact 1-to-1 match with `order_id LIKE 'T%'` and `customer_id = 'C_TEST_QA'`. |
| Separate `REFUNDED` rows (link to parent `order_id`) | -10,005 | **325,642** | Linked 1-to-1 (`Oxxxxxxx-R` -> `Oxxxxxxx`) onto parent `DELIVERED` orders; `0` orphan refunds. |
| Exclude `CANCELLED` orders (retained in cancellation audit) | -8,661 | **316,981** | Clean **DELIVERED** orders across all 16 weeks (**Q1**). |

---

## 2. Detailed Quality Issues & Resolutions

### 2.1 Exact & Cross-System Duplicate Order IDs (Critical)
- **Finding:** `3,702` `order_id` values appear twice (`max = 2` occurrences; `0` appear 3+ times).
  - `1,845` pairs are `app + app`
  - `310` pairs are `legacy_pos + legacy_pos`
  - `1,547` pairs are `app + legacy_pos`
- **Why exact deduplication fails:** Only `1,133` rows are exact byte-for-byte duplicates. The remaining `2,569` duplicate rows differ in raw `source_system`, raw `created_at` timezone representation (UTC `Z` vs IST), and/or raw `city` spelling (`mumbai` vs `Mumbai`).
- **Verification of Zero Conflicts:** After converting `created_at` to IST and canonicalizing `city`, comparing all remaining 13 columns (`customer_id`, `store_id`, `rider_id`, `city_clean`, `created_at_ist`, `status`, `gmv`, `discount`, `delivery_fee`, `promo_code`, `promised_minutes`, `delivered_minutes`, `is_test`) across every duplicate `order_id` group shows **0 conflicting values**.
- **Breakdown of the 3,702 removed duplicate rows:**
  - Non-test (`is_test=False`): `3,685` (`3,461` `DELIVERED`, `123` `REFUNDED`, `101` `CANCELLED`)
  - Test (`is_test=True`): `17` (`16` `DELIVERED`, `1` `CANCELLED`)

### 2.2 UTC vs IST Timestamp Normalization
- **Finding:** `102,224` raw rows (`source_system = 'legacy_pos'`) use UTC format `YYYY-MM-DDTHH:MM:SSZ`; `238,025` raw rows (`source_system = 'app'`) use local IST format `YYYY-MM-DD HH:MM:SS`. Exact 1-to-1 match between `source_system == 'legacy_pos'` and trailing `'Z'`.
- **Impact proof:** Pre-launch (`< 2026-09-28`), `legacy_pos` has `3,438` raw timestamps in UTC hours `00–03`, which convert to `05:30–09:29 IST` (`0` pre-launch orders in IST hours `00–03`). Post-conversion, clean `DELIVERED` spans `2026-08-03 06:00:31` to `2026-11-22 23:59:33` IST (exactly 16 weeks = 112 days).

### 2.3 City Name Standardization (`102,359` raw rows affected)
- **Finding:** `13` raw string variants including trailing whitespace (`"bengaluru "`) map cleanly to the 4 canonical cities:
  - `Bengaluru`: `Bengaluru`, `bengaluru `, `Bangalore`, `BLR`
  - `Mumbai`: `Mumbai`, `mumbai`, `Bombay`
  - `Gurugram`: `Gurugram`, `gurugram`, `Gurgaon`
  - `Hyderabad`: `Hyderabad`, `hyderabad`, `Hyd`
- **Verification:** After mapping, `0` orders have a `city_clean` that disagrees with `stores.city`, `riders.city`, or `customers.city`.

### 2.4 Test Records & Synthetic Financial Anomalies
- **Finding:** `917` raw rows (`900` unique `order_id`s) have `is_test = True`. All `917` rows have `gmv = 1.0`, `customer_id = 'C_TEST_QA'`, `order_id LIKE 'T%'`, and `171` of them carry `discount` between `32.33` and `75.00` (exceeding `gmv = 1.0`).
- **Verification on non-test `DELIVERED` (`316,981` rows):**
  - `gmv <= 0`: `0` rows
  - `discount < 0` or `discount > gmv`: `0` rows (all promo discounts satisfy `round(min(0.15 * gmv, 75.0), 2)`)
  - `delivery_fee < 0`: `0` rows
  - `delivered_minutes` missing or `<= 0`: `0` rows (`min = 4.0`, `max = 27.0`)
  - `promised_minutes` outside `{10, 15}`: `0` rows

### 2.5 Refund Linkage & Timestamp Shift (+6 Hours)
- **Finding:** Every one of the `10,005` clean `REFUNDED` rows has `order_id = <parent_order_id>-R`, links to an existing `DELIVERED` non-test parent order (`0` orphans, `0` test refunds, `0` cancelled refunds), has `gmv < 0` (20%–100% of parent GMV), `discount = 0.0`, `delivery_fee = 0.0`, and `created_at_ist` stamped **exactly +06:00:00 hours** after the parent order.
- **Impact:** `4,303` refunds fall in the opposite night/day window from their parent order, and `33` pre-launch orders have refund rows stamped after `2026-09-28 00:00:00 IST` (while `2026-11-22` evening orders push refund timestamps to `2026-11-23 05:03:47 IST`). Linking by `order_id` ensures every refund is attributed accurately to its parent order's timestamp, window, and city.

### 2.6 Referential Integrity & Dimension Coverage
- `customers.csv` (`42,000`) <-> `experiment_assignment.csv` (`42,000`): **100% 1-to-1 match** (`0` unmapped in either direction; all assigned on `2026-09-28`).
- `orders.csv` (non-test) -> `customers.csv`, `stores.csv` (`28`), `riders.csv` (`240`): **0 orphan foreign keys**.
- Night-enabled store rule: `100%` of post-launch `00:00–03:59 IST` orders (`29,343`) originate from the `16` `night_enabled = True` stores; `0` originate from the `12` `night_enabled = False` stores.

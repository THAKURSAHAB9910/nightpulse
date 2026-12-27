# NightPulse — Feasibility & Methodology Report

**Prepared for:** Vishesh Tomar (`thakursahab9910`)  
**Dataset:** Zippto Night Owl v1.1 (`zippto_night_owl_v1.1.zip`)  
**Challenge Spec:** `zippto_12_questions.txt` / `questions.md`  
**Audit Date:** 27 December 2026  

---

## 1. Executive Feasibility Verdict

**Feasible: YES — High Analytical Precision, Zero Blocker Gaps.**

All 7 source files in `zippto_night_owl_v1.1.zip` (`orders.csv`, `customers.csv`, `stores.csv`, `riders.csv`, `experiment_assignment.csv`, `cost_rider_by_hour.csv`, `cost_sheet.json`) and `questions.md` were extracted, schema-verified, and cross-checked with Python and DuckDB.

Every single one of the **12 mandatory business questions** and all deeper financial, experimental, customer, operational, and simulation objectives can be answered cleanly with **100% referential integrity** after deterministic cleaning—provided four critical data traps are handled correctly.

---

## 2. Four Critical Data Traps Identified During Audit

1. **Cross-System `order_id` Duplicates Hidden Behind Timezone & City Formatting (`2,569` of `3,702` duplicates)**
   - Raw `orders.csv` contains **340,249** rows across **336,547** unique `order_id` values (**3,702** duplicate rows; each duplicated ID appears twice).
   - Naive full-row deduplication (`drop_duplicates()`) removes only **1,133** exact string duplicates and silently leaves **2,569** duplicate orders in the dataset (`1,547` logged in both `app` [IST, space-separated] and `legacy_pos` [UTC `Z`, ISO-8601], plus `1,022` same-system pairs with inconsistent `city` spellings).
   - **Verification:** After converting `legacy_pos` UTC timestamps to IST (`+05:30`) and standardizing `city`, **0 out of 3,702** duplicate `order_id` groups have any conflict in customer, store, rider, timestamp, status, GMV, discount, delivery fee, or delivery latency. Deduplicating on `order_id` after normalization is 100% lossless and deterministic.

2. **Mixed UTC (`legacy_pos`) and IST (`app`) Timestamps (`102,224` raw UTC rows)**
   - Every `source_system = 'legacy_pos'` row (**102,224** raw rows) carries an ISO-8601 UTC timestamp ending in `Z` (1-to-1 exact match).
   - Every `source_system = 'app'` row (**238,025** raw rows) carries a naive IST timestamp (`YYYY-MM-DD HH:MM:SS`).
   - Failing to convert UTC to IST misclassifies **3,438** pre-launch morning `legacy_pos` orders (`06:00–09:29 IST` = `00:30–03:59 UTC`) as pre-launch "night" orders and corrupts post-launch night/day boundaries.

3. **Refund Rows Are Timestamped Exactly +6 Hours After Their Parent Order (`10,005` clean refunds)**
   - Every `REFUNDED` row (`Oxxxxxxx-R`) maps 1-to-1 to a clean `DELIVERED` parent order (`Oxxxxxxx`), with negative `gmv`, `discount = 0`, `delivery_fee = 0`, and `created_at_ist` stamped **exactly +6:00:00 hours** after the parent order.
   - Because of this +6h lag, **4,303 of 10,005** refunds cross the `00:00`/`04:00` night-day boundary (e.g., a `02:55 IST` night order refunded at `08:55 IST` day) and **33** cross the `28 Sep 2026 00:00 IST` launch boundary!
   - **Rule:** Refunds MUST be linked by parent `order_id` (`Oxxxxxxx-R` -> `Oxxxxxxx`) and attributed to the **parent order's** timestamp, night/day segment, and launch flag.

4. **Synthetic Test Records (`917` raw rows / `900` unique `order_id`s)**
   - `is_test = True` matches `order_id LIKE 'T%'` and `customer_id = 'C_TEST_QA'` 1-to-1 (`917` raw rows, `900` after deduplication; `gmv = 1.0`, synthetic discounts up to `₹75.00`). All non-test rows join cleanly to `customers.csv`, `stores.csv`, `riders.csv`, and `experiment_assignment.csv` with **0 orphan foreign keys**.

---

## 3. Financial & Experimental Feasibility Summary

### Financial Accounting Design (`cost_sheet.json` + `cost_rider_by_hour.csv`)
- **Primary Net Revenue & Contribution Margin Basis (Net-GMV Commission Basis):**
  - Reconciles `cost_sheet.json` (`Net revenue = 22% of (GMV - discount) + delivery fee`) directly with `questions.md` (`Refunds are separate negative rows linked by order_id`, `gmv_refund < 0`, `discount_refund = 0`, `delivery_fee_refund = 0`):
    $$\text{Net Revenue} = 0.22 \times (\text{GMV} - \text{Refund} - \text{Discount}) + \text{Delivery Fee}$$
    $$\text{Contribution Margin} = \text{Net Revenue} - \text{Rider Cost}_{\text{hour}} - ₹7 - \text{Night Store Fixed Cost}$$
  - **Night Store Fixed Cost:** `16` night-enabled stores (`4` per city) $\times$ `56` nights (`2026-09-28` through `2026-11-22`) $= 896$ store-nights $\times$ ₹2,300 $= ₹2,060,800$ (`₹515,200` per city). Calculated over the full `stores(night_enabled=True) CROSS JOIN calendar` grid so zero-order store-nights are always included (in the observed dataset, all `896` store-nights have $\ge 10$ orders, minimum `10` in Gurugram).
- **Sensitivity Basis (1P Unrecovered Inventory Loss Basis):**
  - Treats `100%` of refunded value as unrecovered (`0.22` lost margin + `0.78` unrecovered perishable COGS), avoiding any double-counting:
    $$\text{CM}_{\text{1P}} = 0.22 \times (\text{GMV} - \text{Discount}) + \text{Delivery Fee} - \text{Refund} - \text{Rider Cost}_{\text{hour}} - ₹7 - \text{Night Store Cost}$$
  - **Robustness:** Both bases produce the exact same executive conclusions: Night is unprofitable overall (`-₹24.36` primary / `-₹34.44` 1P vs Day `+₹94.88` / `+₹86.76`), **Hyderabad** is the worst-performing city (`-₹54.67` / `-₹63.64`), Gurugram is close behind (`-₹53.49` / `-₹63.53`), and Bengaluru is closest to break-even (`-₹4.69` / `-₹15.06`).

### Randomized Experiment Feasibility (`experiment_assignment.csv`)
- **Randomization Unit:** `customer_id` (`42,000` assigned users on `2026-09-28`; `21,098` `free_delivery`, `20,902` `control`; exact 1-to-1 match with `customers.csv`).
- **Pre-Launch Balance:** Verified balanced across cities (~50/50 split) and pre-launch Weeks 1–8 order frequency (`3.408` vs `3.414` orders/user) and GMV (`₹1,961.78` vs `₹1,972.91`).
- **Treatment Verification:** Post-launch night `delivery_fee` is `₹0.00` for 100% of `free_delivery` orders and `₹25.00` for 100% of `control` orders; day `delivery_fee` is `₹15.00` for both groups.
- **Primary ITT Finding:** `free_delivery` lifts night orders/assigned user by **+14.85%** (`0.7467` vs `0.6501`, `+0.0966`, 95% CI `[0.0670, 0.1262]`, $p = 1.66 \times 10^{-10}$) with **zero day cannibalization** (`+0.95%`, $p = 0.275$). However, **weekly lift decayed from +36.6% (Week 9) to -0.03% (Week 16, $p = 0.994$)** and **variable contribution per assigned user fell -33.1% (`-₹12.73/user`, $p = 7.3 \times 10^{-54}$)**.

---

## 4. Planned Technical Architecture

1. **Deterministic Data Pipeline (`src/nightpulse/pipeline.py` + `sql/`):** Raw CSV/JSON -> normalized Parquet & DuckDB warehouse (`nightpulse.duckdb`) with complete audit counters.
2. **Modular Analytical Engine (`src/nightpulse/`):** Separate tested modules for `questions`, `financials`, `experiment`, `cities`, `customers`, `operations`, `simulator`, and `ai_assistant`.
3. **Grounded GenAI Layer (`src/nightpulse/ai_assistant.py`):** OpenAI function-calling + deterministic fallback bound strictly to verified DuckDB/Python tool outputs; benchmarked against a 40+ question evaluation suite (`evals/eval_questions.json`).
4. **Investigative Product (`app.py` + `ui/`):** 9-section Streamlit + Plotly investigative workspace matching NightPulse's graphite/warm-neutral visual architecture.
5. **Reproducible Verification (`tests/` + `docs/CFO_REPORT.md`):** Automated Pytest unit/integration/regression suite and verified executive CFO report.

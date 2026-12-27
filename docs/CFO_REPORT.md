# Zippto Night Owl — Executive CFO & Strategy Investigation Report

**Prepared by:** Vishesh Tomar (`thakursahab9910`) via **NightPulse**  
**Period Covered:** 16 Weeks (`3 Aug 2026 – 22 Nov 2026 IST`; Night Launch: `28 Sep 2026 00:00 IST`)  
**Scope:** 340,249 raw order rows -> 316,981 cleaned delivered orders; 42,000 RCT users; 28 dark stores across 4 cities  

---

## 1. Executive Summary

Both the CFO's financial concern and Growth's demand hypothesis capture partial truths—**but neither a blanket shutdown nor continuing free delivery is optimal.**

1. **Late-Night Operations Are Losing Money Today (CFO Validated):** Across the 8 weeks since launch (`28 Sep – 22 Nov 2026`), Zippto delivered **29,343 night orders** (`16.89%` of post-launch volume) at an average contribution margin of **−₹24.36/order** on our primary Net-GMV commission basis (**−₹714,893** total loss) and **−₹34.44/order** under a stricter 1P unrecovered-refund loss sensitivity (**−₹1,010,511** total loss). By contrast, daytime orders earn **+₹94.88/order** (`+₹86.76` 1P).
2. **Why Night Economics Fail:** Variable unit economics before dark-store rent are actually **positive (+₹45.87/order primary; +₹35.79 1P)**, even with a blended 53.7% free-delivery subsidy. Night turns negative solely because **₹2,060,800 in fixed night store costs** (`16 stores × 56 nights × ₹2,300`) adds **₹70.23/order** overall—and **₹101.80/order** in under-utilized Hyderabad.
3. **Free Delivery Generated Incremental Demand, Destroyed Profit, and Failed to Build Long-Term Habit (Growth Refuted on ROI):** In the 42,000-user randomized experiment (`free_delivery` `₹0` vs `control` `₹25`), waiving the delivery fee lifted 8-week night orders/user by **+14.85%** (`0.7467` vs `0.6501`, $p = 1.66 \times 10^{-10}$) with **zero day-order cannibalization** (`+0.95%`, $p = 0.275$). **However**, the weekly lift decayed monotonically from **+36.57% in Week 9 to −0.03% in Week 16 ($p = 0.994$)**, while variable contribution per assigned user plunged **−33.13%** (**−₹12.73/user**, $p = 7.31 \times 10^{-54}$).
4. **Actionable Turnaround Verdict:** **End blanket free delivery (`₹25` fee standard), scale Bengaluru (which already clears break-even density at `₹25`), optimize Mumbai (`-₹3.71/order` from break-even at `₹25`), and consolidate Gurugram and Hyderabad from 4 night stores to 1–2 hub stores (or pause low-density stores).** Modeling a conservative reform scenario (`₹25` fee, `2` hub stores/city, `1.81%` refund parity, `50%` lower `NIGHT15` promos, and `-10%` volume adjustment) flips 8-week Night CM from **−₹714,893** to **+₹591,954 (+₹22.42/order)**.

---

## 2. Business Context & Epistemic Separation

Zippto operates 7 dark stores in each of 4 cities (**Bengaluru, Mumbai, Gurugram, Hyderabad**; 28 stores total). On **28 September 2026**, Zippto enabled **midnight-to-4 AM (00:00–03:59 IST)** operations across 16 stores (`4` per city) and launched a user-level randomized controlled trial waiving the `₹25` night delivery fee for `21,098` users (`free_delivery`) while keeping `₹25` for `20,902` users (`control`).

Throughout this report, evidence is partitioned strictly into four tiers:
- **Observed Descriptive Findings:** Cleaned 16-week operational, financial, and cohort distributions (`clean_delivered_orders`).
- **Randomized Experiment Findings:** Causal Intention-to-Treat (ITT) contrasts across all `42,000` assigned users (`experiment_users`).
- **Explicit Accounting Assumptions:** Primary vs 1P refund treatment and fixed store-night cost allocation (`cost_sheet.json`).
- **Hypotheses & Scenario Projections:** Deterministic sensitivity tests (`NightShift Simulator`) explicitly flagged as non-forecasts.

---

## 3. Dataset Overview & Cleaning Methodology

| Pipeline Stage | Rows Removed | Rows Remaining | Verified Control Check |
|---|---:|---:|---|
| Raw `orders.csv` | — | **340,249** | `238,025` `app` (IST) + `102,224` `legacy_pos` (UTC `Z`) |
| Standardize UTC->IST & city aliases, deduplicate `order_id` | -3,702 | **336,547** | `1,133` exact + `2,569` cross-system/spelling; **0 normalized conflicts** |
| Remove test records (`is_test = True`) | -900 | **335,647** | Exact 1-to-1 with `order_id LIKE 'T%'` & `C_TEST_QA` |
| Link & separate `REFUNDED` rows (`-R` -> parent `order_id`) | -10,005 | **325,642** | **0 orphan refunds**; eliminates exact **+6h** timestamp lag distortion |
| Exclude `CANCELLED` orders (retained for ops audit) | -8,661 | **316,981** | Clean **DELIVERED** orders across 16 weeks (`0` orphan FKs) |

**Critical Audit Insight:** Failing to normalize `legacy_pos` UTC timestamps and `city` aliases before deduplicating leaves `2,569` hidden duplicate orders in the database, and failing to link `-R` refund rows to parent orders misclassifies `4,303` refunds across night/day boundaries and `33` across the `28 Sep` launch boundary.

---

## 4. All 12 Required Competition Answers

| # | Question | Verified Final Answer |
|---|---|---|
| **Q1** | Cleaned delivered orders (16 weeks) | **316,981 delivered orders** |
| **Q2** | Net GMV by city since launch, ranked | **#1 Bengaluru: ₹32,123,771.74** \| **#2 Mumbai: ₹29,164,027.49** \| **#3 Gurugram: ₹17,017,372.66** \| **#4 Hyderabad: ₹16,815,852.52** |
| **Q3** | Night order share since launch (%) | **16.89%** (`29,343 / 173,726`) |
| **Q4** | Night and day AOV (GMV) since launch | **Night: ₹475.08** \| **Day: ₹575.30** |
| **Q5** | Night and day on-time delivery % | **Night: 80.31%** (15-min SLA) \| **Day: 66.58%** (10-min SLA) |
| **Q6** | Night and day CM per order | **Night: −₹24.36** (1P: −₹34.44; Ex-Ref: −₹21.52) \| **Day: +₹94.88** (1P: +₹86.76; Ex-Ref: +₹97.17) |
| **Q7** | Most negative night CM/order city | **Hyderabad** (**−₹54.67/order** primary; **−₹63.64/order** 1P) |
| **Q8** | Night repeat customer rate | **85.72%** (`7,687 / 8,968` active night customers with 2+ orders) |
| **Q9** | Night and day refund rates (GMV %) | **Night: 2.72%** (`4.62%` order incidence) \| **Day: 1.81%** (`2.99%` order incidence) |
| **Q10** | Duplicate order rows removed | **3,702 rows** (`1,133` exact + `2,569` cross-system/spelling; `3,685` non-test / `17` test) |
| **Q11** | Raw rows with timestamps in UTC | **102,224 raw rows** (`30.04%` of `340,249`; 1-to-1 with `legacy_pos`) |
| **Q12** | Experiment night orders/user & % lift | **Free Delivery: 0.7467** \| **Control: 0.6501** \| **Lift: +14.85%** (`+0.0966/user`, $p = 1.66 \times 10^{-10}$) |

*(Full reproducible DuckDB SQL, definitions, denominators, filters, and assumptions for every question are documented in `sql/02_answer_12_questions.sql` and live-queryable in NightPulse Section H: Evidence Desk.)*

---

## 5. Financial Performance & Unit Economics Decomposition

### Night vs. Day Per-Order Economics (Post-Launch, Primary Net-GMV Basis)

| Component (₹ per Order) | Night (`n = 29,343`) | Day (`n = 144,383`) | Night − Day Gap |
|---|---:|---:|---:|
| Gross GMV | ₹475.08 | ₹575.30 | −₹100.22 |
| Gross Margin on GMV (22%) | ₹104.52 | ₹126.57 | −₹22.05 |
| Promo Discount Drag (22%) | −₹2.39 | −₹2.58 | +₹0.19 |
| Refund Impact (22% of Refunded GMV) | −₹2.84 | −₹2.29 | −₹0.55 |
| Delivery Fee Collected | +₹11.58 | +₹15.00 | −₹3.42 |
| **Net Revenue per Order** | **₹110.87** | **₹136.70** | **−₹25.83** |
| Rider Cost (`₹58` Night vs `₹34.81` Day) | −₹58.00 | −₹34.81 | −₹23.19 |
| Packaging Cost | −₹7.00 | −₹7.00 | ₹0.00 |
| **Variable Contribution Margin** | **+₹45.87** | **+₹94.88** | **−₹49.02** |
| Night Store Fixed Cost (`896 × ₹2,300`) | −₹70.23 | ₹0.00 | −₹70.23 |
| **Net Contribution Margin (Primary)** | **−₹24.36** | **+₹94.88** | **−₹119.25** |
| *Sensitivity: 1P Full-Refund Basis (−100%)* | *−₹34.44* | *+₹86.76* | *−₹121.20* |

**Key Financial Insight:** Night operations do **not** lose money on variable fulfillment (`+₹45.87/order` primary, `+₹35.79` 1P). They lose money because `32.75` orders/store-night across `896` store-nights (`0` zero-order store-nights observed) falls below the **50.1 orders/store-night blended break-even** (`64.3` under 1P). However, among **Control (`₹25` fee)** orders alone, variable CM jumps to **+₹59.13/order** (`+₹49.01` 1P), lowering break-even to just **38.9 orders/store-night** (`46.9` 1P).

---

## 6. Randomized Experiment Findings (42,000 ITT Users)

- **Integrity & Balance:** `customer_id` randomization across `21,098` `free_delivery` and `20,902` `control` users shows **0 duplicate assignments**, balanced city split ($\chi^2 p = 0.4925$), and pre-launch balance on Weeks 1–8 orders (`3.408` vs `3.414`, $|SMD| = 0.003$) and GMV (`₹1,961.78` vs `₹1,972.91`, $|SMD| = 0.008$).
- **Primary ITT Lift (Zero-Order Users Preserved):** `78.47%` of treatment and `78.82%` of control users placed zero night orders. Including all `42,000` users:
  - Night orders/user: **0.7467 vs 0.6501** (`+0.0966`, 95% CI `[0.0670, 0.1262]`; **+14.85%** relative lift, 95% CI `[+10.0%, +19.7%]`; Welch $t = 6.39$, $p = 1.66 \times 10^{-10}$; Mann-Whitney $p = 8.95 \times 10^{-3}$).
- **No Day Cannibalization:** Day orders/user moved `+0.95%` (`3.4539` vs `3.4213`, $p = 0.275$), yielding **+3.17%** total order growth (`4.2006` vs `4.0714`, $p = 1.16 \times 10^{-4}$).
- **Subgroup Effects (Holm-Bonferroni Corrected):** Mumbai (`+18.12%`, $p_{\text{holm}} = 8.2 \times 10^{-5}$), Gurugram (`+21.88%`, $p_{\text{holm}} = 4.4 \times 10^{-4}$), and Bengaluru (`+10.74%`, $p_{\text{holm}} = 0.011$) reached significance, while Hyderabad (`+10.47%`, $p_{\text{holm}} = 0.056$) was borderline.
- **Why Growth's Subsidy Case Collapses:**
  1. **Novelty Decay:** Weekly lift dropped steadily from **+36.57%** (Week 9, $p = 5.6 \times 10^{-17}$) -> **+27.19%** (W10) -> **+12.05%–14.42%** (W11–W14) -> **+7.47%** (W15, NS) -> **−0.03%** (Week 16, $p = 0.994$).
  2. **Negative Financial ROI:** Variable CM per assigned user fell from **₹38.44 (Control)** to **₹25.71 (Free Delivery)** — a **−₹12.73/user (−33.13%) destruction** ($p = 7.31 \times 10^{-54}$).

---

## 7. City Analysis & Capital Allocation

| City | Night Orders | Orders / Store-Night | Night CM/Ord (Primary) | Night CM/Ord (1P) | Break-Even (@ ₹25 Fee) | Projected CM (@ ₹25 Fee) | Recommended Stance |
|---|---:|---:|---:|---:|---:|---:|---|
| **Bengaluru** | 10,070 | **44.95** | −₹4.69 | −₹15.06 | 39.1 | **+₹4.88/order** | **Scale with ₹25 Delivery Fee** |
| **Mumbai** | 8,973 | **40.06** | −₹12.34 | −₹22.73 | 39.0 | **−₹3.71/order** | **Optimize & Re-Price Delivery** |
| **Gurugram** | 5,239 | 23.39 | −₹53.49 | −₹63.53 | 39.6 | −₹50.94/order | **Consolidate 4 -> 2 Hubs / Pause** |
| **Hyderabad** | 5,061 | 22.59 | **−₹54.67** | **−₹63.64** | 37.6 | −₹46.02/order | **Consolidate 4 -> 2 Hubs / Pause** |

*(Control-rate counterfactual uses city control orders/user scaled to 100% population and Control variable CM/order against full 224 store-nights.)*

---

## 8. Customer Behaviour & Operational Opportunities

- **Descriptive Customer Footprint:** Out of `42,000` customers, `7,740` (`18.43%`) shopped both Day and Night, `1,228` (`2.92%`) were Night-Only, `28,612` (`68.12%`) were Day-Only, and `4,420` (`10.52%`) were inactive post-launch. Pre-launch heavy users (`6+` W1–W8 orders) adopted night delivery at **27.0%** vs **15.8%** among `0`-order pre-launch users.
- **SLA Illusion:** Night on-time rate (`80.31%`) exceeds Day (`66.58%`) only because Zippto relaxed night `promised_minutes` from `10` to `15`. Actual delivery latency is `12.51 min` at night vs `9.12 min` by day; only **28.35%** of night orders finish within `10 min`.
- **Refund Hygiene:** Night refunds (`2.72%` GMV / `4.62%` order incidence) show **no correlation with late delivery** (`4.68%` on-time vs `4.40%` late), indicating night-shift picking, cold-chain, or inventory quality defects rather than courier speed.
- **Hourly Concentration:** `00:00–01:59 IST` captures **71.8%** of night orders (`21,077`), whereas `03:00–03:59 IST` generates just **10.1%** (`2,963`) alongside the worst refund rate (**3.26% GMV**). No weekend night surge exists (`~510–538` orders every night of the week).

---

## 9. Scenario Analysis (Sensitivity Exploration — Not a Forecast)

| Scenario (All Cities, 8-Week Scale, Primary Basis) | Orders | Store-Nights | Orders/Night | Net CM / Order | Total Night CM |
|---|---:|---:|---:|---:|---:|
| **Observed Baseline (Actual Blend)** | 29,343 | 896 | 32.8 | **−₹24.36** | **−₹714,893** |
| **Upside Reform (`₹25` fee, `2` hub stores/city, `1.81%` refund, `-50%` `NIGHT15`, `-10%` vol)** | 26,409 | 448 | 58.9 | **+₹22.42** | **+₹591,954** |
| **Downside Stress (`₹0` fee, `₹64` rider, `3.5%` refund, `4` stores/city)** | 29,343 | 896 | 32.8 | **−₹42.76** | **−₹1,254,636** |

---

## 10. Limitations & What the Data Fails to Establish

1. **8-Week Observation Horizon:** Cannot verify 6-month/12-month LTV or retention beyond 22 Nov 2026.
2. **No Store Cost Breakdown:** `₹2,300/store-night` is an aggregate fixed fee; we cannot verify whether closing `03:00–04:00` proportionally saves store overhead (`25%`) or remains fixed for the overnight shift.
3. **No SKU / Category Margin Mix:** Cannot test whether high-margin snacks vs low-margin staples explain the `₹100.22` smaller night basket or `2.72%` refund rate.
4. **No Cross-City Dark-Store Catchment Radius Data:** Consolidating 4 -> 2 stores assumes overlapping delivery zones can maintain the 15-min SLA without rider cost inflation.

---

## 11. Final Recommendation & Next-Step Action Plan

**Decision:** **Adopt a Tiered Night Operating Strategy — Do NOT shut down globally, and immediately terminate blanket free delivery.**

| Horizon | Concrete Action | Quantified Target / Guardrail |
|---|---|---|
| **Week 1 (Immediate)** | End `₹0` free delivery; standardize `₹25` night delivery fee across all users (keep `NIGHT15` targeted only at `₹600+` baskets). | Restores `+₹24.70/order` variable CM; flips Bengaluru to **+₹4.88/order** immediately. |
| **Weeks 2–3** | Consolidate **Gurugram** and **Hyderabad** from 4 night stores -> **2 central hub stores** (or pilot 00:00–02:00 closing in lowest-density zones). | Halves Tier-2 fixed store burn (`₹1.03M -> ₹0.52M`), pushing density from `23` -> `~40+` orders/hub-night. |
| **Weeks 3–4** | Audit night-shift inventory picking & cold-chain in `SHYD03` (`3.35%` refund), `SGUR03` (`3.08%`), `SBEN03` (`3.03%`) and `03:00–04:00` tail hour (`3.26%`). | Close the `0.91 pp` refund gap vs daytime (`2.72% -> 1.81%`). |
| **Weeks 5–8** | Run a **catchment & AOV basket-threshold experiment** (e.g., `₹25` fee under `₹599`, `₹0` above `₹599` vs `₹25` flat) in Mumbai and consolidated Tier-2 hubs. | Validate whether minimum-order-value thresholds raise AOV toward `₹550+` without repeating blanket margin erosion. |

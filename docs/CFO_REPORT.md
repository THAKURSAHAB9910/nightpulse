# NightPulse: Late-Night Grocery Delivery Profitability, Experimentation & Strategy Report
**Zippto Night Owl (00:00–04:00 IST) Business & Experimentation Investigation**

**By:** Vishesh Tomar  
**Date:** 27 December 2026  

---

## Executive CFO Memorandum

**TO:** Chief Financial Officer & Executive Leadership, Zippto  
**FROM:** Vishesh Tomar  
**DATE:** 27 December 2026  
**SUBJECT:** Midnight-to-4 AM Launch Verdict — Selective Continuation via Pricing & Dark-Store Consolidation  

### Bottom Line Decision
Auditing **340,249 raw order records** (`316,981` cleaned delivered orders over `16` weeks) and evaluating Zippto's **42,000-user randomized free-delivery experiment** shows that both sides of the internal debate capture half the truth. **Late-night delivery is losing money today (`−₹24.36/order`, or `−₹714,893` over `8` weeks; `−₹34.44/order` if refunded perishables are 100% unrecovered).** However, shutting down the channel nationwide—or extending blanket free delivery—would destroy real value. Zippto should adopt **selective continuation**: end blanket free delivery immediately, keep `4` dark stores running at midnight in high-density Bengaluru and Mumbai, and consolidate Gurugram and Hyderabad from `4` stores down to `2` hubs each.

### Three Core Findings
1. **Fulfillment makes money; under-utilized night stores lose it.** Before fixed dark-store rent, every night order already contributes **+₹45.87/order** in variable margin (`+₹35.79/order` under 1P perishable write-offs)—even with `₹100.22` smaller baskets (`₹475.08` vs `₹575.30`) and higher rider pay (`₹58.00` vs `₹34.81`). The net loss comes from **₹2,060,800 in fixed dark-store overhead** (`16 stores × 56 nights × ₹2,300`), which adds **₹70.23/order** overall—and **₹101.80/order** in low-density Hyderabad.
2. **Free delivery lifted trial demand, hurt unit margin, and faded to zero by Week 16.** Across all `42,000` assigned users (preserving zero-order customers), waiving the `₹25` delivery fee lifted 8-week night orders/user by **+14.85%** (`0.7467` vs `0.6501`, `p = 1.66e-10`) without daytime cannibalization (`+0.95%`, `p = 0.275`). However, weekly lift fell monotonically from **+36.57% in Week 9 down to −0.03% in Week 16 (`p = 0.994`)**, while variable contribution per assigned user dropped **−33.13% (`−₹12.73/user`)**.
3. **Standard ₹25 pricing flips Bengaluru profitable; Tier-2 cities require hub consolidation.** At Control's `₹25` delivery fee, variable margin rises to **+₹59.13/order**, dropping store break-even from `50.1` to **~38.9 orders/store-night**. **Bengaluru (`44.96` orders/night)** clears break-even immediately (`+₹4.88/order` projected), and **Mumbai (`40.06/night`)** nears break-even (`−₹3.71/order`), whereas **Gurugram (`−₹53.49/order`)** and **Hyderabad (`−₹54.67/order`)** operate four half-empty stores each (`~23` orders/night).

### City Action Matrix & 30-Day Rollout

| City | Night Orders / Store-Night | Observed CM/Ord (Primary / 1P) | Break-Even (@ ₹25 Fee) | Control-Rate Projection | Recommended Strategy |
|---|---:|---:|---:|---:|---|
| **Bengaluru** | **44.96** | −₹4.69 / −₹15.06 | 39.1 | **+₹4.88/order** | Retain `4` stores; restore `₹25` fee |
| **Mumbai** | **40.06** | −₹12.34 / −₹22.73 | 39.0 | −₹3.71/order | Retain `4` stores; restore `₹25` fee & trim promo drag |
| **Gurugram** | 23.39 | −₹53.49 / −₹63.53 | 39.6 | −₹50.94/order | Consolidate `4` night stores → `2` central hubs |
| **Hyderabad** | 22.59 | −₹54.67 / −₹63.64 | 37.6 | −₹46.02/order | Consolidate `4` night stores → `2` central hubs |

- **Week 1 (Pricing Reset):** Terminate blanket `₹0` delivery and reinstate `₹25` night delivery across all cohorts; reserve `NIGHT15` promotions for baskets above `₹600`.
- **Weeks 2–3 (Footprint Consolidation):** Consolidate midnight coverage in Gurugram and Hyderabad from `4` stores to `2` central hubs per city, halving Tier-2 store overhead (`₹1.03M → ₹0.52M` over `8` weeks).
- **Weeks 2–4 (Quality Audit):** Address night-shift picking accuracy and cold-chain handling driving the **2.72% night refund rate** (vs `1.81%` day), especially during `03:00–03:59` (`3.26%` GMV) and at `SHYD03` (`3.35%`).
- **Expected Sensitivity Outcome (Not a Predictive Forecast):** Reinstating the `₹25` fee alongside day-parity refunds (`1.81%`) and `-50%` promo drag yields positive contribution even with selective Tier-2-only consolidation (`+₹76,754` at `672` store-nights under `-10%` volume); extending `2`-hub night consolidation across all `4` cities (`448` store-nights) expands 8-week night margin from **−₹714,893** to **+₹591,954 (+₹22.42/order)**.

---

## 1. Data Integrity & Cleaning Reconciliation

Before running business or experimental queries, every raw transaction log over the 16-week span (`3 August – 22 November 2026 IST`) was standardized and reconciled. Four data anomalies would have materially distorted uncleaned figures:

| Pipeline Stage | Rows Removed | Rows Left | Analytical Safeguard Applied |
|---|---:|---:|---|
| **Raw Operational Ingestion** | — | **340,249** | Combined `238,025` mobile-app rows (IST) and `102,224` legacy-POS rows stamped in UTC (`Z`). |
| **Timestamp, City & Order-ID Dedup** | −3,702 | **336,547** | Normalized UTC → IST (`+05:30`) and `13` city aliases (`bengaluru`, `BLR`, etc.) first—eliminating `1,133` exact duplicates plus `2,569` cross-system/spelling copies with zero conflicting fields. |
| **Exclude QA Test Traffic** | −900 | **335,647** | Removed `917` synthetic `₹1.00` QA test records (`17` duplicated) carrying up to `₹75` test promos. |
| **Link & Isolate Refund Adjustments** | −10,005 | **325,642** | Linked `-R` refund entries back to parent delivered orders, fixing a systematic **+6:00:00** timestamp delay that otherwise misclassified `4,303` refunds across Day/Night and `33` across Launch. |
| **Exclude Cancelled Attempts** | −8,661 | **316,981** | Separated cancelled orders (retained for operational tracking), leaving **316,981 cleaned delivered orders** with `100%` store, rider, and customer referential integrity. |

---

## 2. All 12 Competition Questions — Verified Findings

| # | Question | Verified Final Answer | Definition, Population & Business Context |
|---|---|---|---|
| **Q1** | Cleaned delivered orders across all 16 weeks | **316,981 delivered orders** | All unique non-test `DELIVERED` orders (`3 Aug – 22 Nov 2026 IST`). |
| **Q2** | Net GMV by city since launch, ranked | **#1 Bengaluru: ₹32,123,771.74**<br>**#2 Mumbai: ₹29,164,027.49**<br>**#3 Gurugram: ₹17,017,372.66**<br>**#4 Hyderabad: ₹16,815,852.52** | Clean delivered orders `>= 28 Sep 2026 00:00 IST` (`Gross GMV − linked refunds`). Bengaluru and Mumbai generate `62.6%` of post-launch Net GMV. |
| **Q3** | Night order share since launch | **16.89%** (`29,343 / 173,726`) | Share of post-launch delivered orders placed between `00:00` and `03:59 IST`. |
| **Q4** | Night and day AOV (gross GMV) since launch | **Night: ₹475.08 \| Day: ₹575.30** | Mean gross basket value across delivered orders; night baskets sit `₹100.22` (`−17.4%`) below daytime baskets. |
| **Q5** | Night and day on-time delivery percentages | **Night: 80.31% \| Day: 66.58%** | Share arriving within SLA (`15 min` at night vs `10 min` by day). Actual mean delivery time is slower at night (`12.51m` vs `9.12m`). |
| **Q6** | Night and day contribution margin per order | **Night: −₹24.36** (`1P: −₹34.44`)<br>**Day: +₹94.88** (`1P: +₹86.76`) | Primary `22%` Net-GMV basis; incorporates all `896` night store-nights (`16 stores × 56 nights = ₹2,060,800`). |
| **Q7** | City with most negative night CM per order | **Hyderabad** (`−₹54.67/order` primary; `−₹63.64/order` 1P) | Followed closely by Gurugram (`−₹53.49`); low night density (`22.59` orders/store-night) pushes fixed store cost to `₹101.80/order`. |
| **Q8** | Night repeat customer rate | **85.72%** (`7,687 / 8,968`) | Share of active post-launch night shoppers placing `2+` night orders in `8` weeks (descriptive engagement, not causal habit). |
| **Q9** | Night and day refund rates | **Night: 2.72% \| Day: 1.81%** | Linked refunded GMV divided by gross GMV (`4.62%` night vs `2.99%` day order refund incidence). |
| **Q10** | Duplicate order rows removed | **3,702 rows** | `1,133` exact duplicates plus `2,569` cross-system and city-spelling duplicates removed after normalization. |
| **Q11** | Raw rows with UTC timestamps | **102,224 rows** (`30.04%` of `340,249`) | Every legacy POS row carried UTC `Z` timestamps; converting to IST prevents `3,438` false pre-launch night records. |
| **Q12** | Night orders per assigned user & % lift | **Free Delivery: 0.7467 \| Control: 0.6501**<br>**Lift: +14.85%** (`+0.0966/user`, `p = 1.66e-10`) | Unbiased Intention-to-Treat ratio across all `42,000` assigned users (`21,098` treatment vs `20,902` control), preserving zero-order users. |

---

## 3. Financial Unit Economics & Refund Sensitivity

Breaking down every rupee per order reveals that variable fulfillment is not the culprit behind midnight losses—idle fixed store rent is:

| Per-Order Component (₹, Since Launch) | Night (`n = 29,343`) | Day (`n = 144,383`) | Night − Day Gap |
|---|---:|---:|---:|
| Gross Merchandise Value (AOV) | ₹475.08 | ₹575.30 | −₹100.22 |
| Gross Margin (`22%` of GMV) | +₹104.52 | +₹126.57 | −₹22.05 |
| Promo Discount Margin Drag (`22%` of Discounts) | −₹2.39 | −₹2.58 | +₹0.19 |
| Refund Margin Impact (`22%` of Refunded GMV) | −₹2.84 | −₹2.29 | −₹0.55 |
| Delivery Fee Collected | +₹11.58 | +₹15.00 | −₹3.42 |
| **Net Revenue per Order (Primary)** | **₹110.87** | **₹136.70** | **−₹25.83** |
| Rider Expense (`₹58` Night avg vs `₹34.81` Day avg) | −₹58.00 | −₹34.81 | −₹23.19 |
| Packaging Expense | −₹7.00 | −₹7.00 | ₹0.00 |
| **Variable Contribution Margin** | **+₹45.87** | **+₹94.88** | **−₹49.02** |
| Night Store Fixed Cost (`896 store-nights × ₹2,300`) | −₹70.23 | ₹0.00 | −₹70.23 |
| **Net Contribution Margin (Primary Net-GMV)** | **−₹24.36** | **+₹94.88** | **−₹119.25** |
| *Sensitivity 1: 1P Unrecovered Refund (−100%)* | *−₹34.44* | *+₹86.76* | *−₹121.20* |
| *Sensitivity 2: Ex-Refund Delivered Benchmark (0%)* | *−₹21.52* | *+₹97.17* | *−₹118.69* |

### Accounting Discipline: Zero Refund Double-Counting & Zero-Order Protection
- **Refund Methodology:** Zippto earns a `22%` commission on net order value (`GMV − discount`) plus delivery fees. Our **Primary Basis** reduces that commissionable GMV base by linked refunds (`0.22 × (GMV − Refund − Discount) + Delivery Fee`), preventing double-counting refunds as both lost GMV and a full `100%` write-off (`122%` penalty). Our conservative **1P Perishable Sensitivity** models full `100%` write-offs (`0.22` margin + `0.78` unrecovered COGS); every strategic ranking remains identical.
- **Zero-Order Store-Night Allocation:** Store rent (`₹2,300/night`) is allocated across the complete `16 night stores × 56 post-launch dates = 896 store-nights` calendar grid (`₹2,060,800` total; `₹515,200` per city) so any zero-order store-night automatically enters the fixed-cost numerator rather than silently dropping.

---

## 4. Randomized Free-Delivery Experiment (42,000 Users)

Every eligible user (`42,000` customers) was randomized `1:1` on `28 September 2026` at the `customer_id` level (`21,098` `free_delivery` vs `20,902` `control`, zero duplicate assignments). Baseline covariates balanced cleanly across cities (chi-square `p = 0.4925`) and prior Weeks 1–8 order velocity (`3.408` vs `3.414` orders/user, `|SMD| = 0.003`). Preserving all non-ordering users (`78.47%` treatment; `78.82%` control) yields an unbiased Intention-to-Treat evaluation:

| Experimental Metric (All 42,000 Users) | Control | Free Delivery | Absolute Diff | Relative Lift | Welch p-value | Strategic Interpretation |
|---|---:|---:|---:|---:|---:|---|
| **Night Orders / User (Primary)** | **0.6501** | **0.7467** | **+0.0966** | **+14.85%** | **1.66e-10** | Proves true demand elasticity (`95% CI: +10.0% to +19.7%`) |
| **Day Orders / User (Cannibalization Check)** | 3.4213 | 3.4539 | +0.0326 | +0.95% | 0.275 | No substitution away from daytime orders |
| **Total Platform Orders / User** | 4.0714 | 4.2006 | +0.1292 | +3.17% | 1.16e-04 | Net incremental orders across all hours |
| **Night Variable CM / User (Primary)** | **₹38.44** | **₹25.71** | **−₹12.73** | **−33.13%** | **7.31e-54** | Waiving `₹25` destroyed unit profitability |
| **Week 9 Launch vs. Week 16 Final** | `0.0794 → 0.0842` | `0.1084 → 0.0842` | `+0.0290 → 0.0000` | **+36.6% → −0.03%** | `5.6e-17 → 0.994` | Initial novelty surge evaporated completely by Week 16 |

---

## 5. Geographic Performance, Customer Overlap & Operations

- **Four-City Financial & Experiment Split:** Because each city operates `4` dark stores (`₹515,200` night store overhead over `8` weeks), unit economics track store density directly:
  - **Bengaluru:** `10,070` night orders (`44.96/store-night`), `₹51.16` store cost/order, `−₹4.69` primary CM/order (`−₹15.06` 1P), `+10.74%` RCT lift (`Holm p = 0.011`).
  - **Mumbai:** `8,973` night orders (`40.06/store-night`), `₹57.42` store cost/order, `−₹12.34` primary CM/order (`−₹22.73` 1P), `+18.12%` RCT lift (`Holm p = 8.2e-5`).
  - **Gurugram:** `5,239` night orders (`23.39/store-night`), `₹98.34` store cost/order, `−₹53.49` primary CM/order (`−₹63.53` 1P), `+21.88%` RCT lift (`Holm p = 4.4e-4`).
  - **Hyderabad:** `5,061` night orders (`22.59/store-night`), `₹101.80` store cost/order, `−₹54.67` primary CM/order (`−₹63.64` 1P), `+10.47%` RCT lift (`Holm p = 0.056`).
- **Customer Repeat Engagement vs. Causality:** Of `42,000` users post-launch, `7,740` (`18.43%`) ordered both day and night, `1,228` (`2.92%`) ordered night-only, `28,612` (`68.12%`) shopped day-only, and `4,420` (`10.52%`) placed no orders. Although `85.72%` (`7,687 / 8,968`) of night buyers ordered `2+` times in `8` weeks, that cohort repeat figure is strictly descriptive—it does not establish causal free-delivery habit formation given Week 16 treatment parity.
- **Operational Realities (SLA Illusion & Root Cause of Night Refunds):** Night on-time performance (`80.31%` vs `66.58%` day) reflects a relaxed `15-minute` night promise vs `10-minute` daytime SLA (`12.51 min` actual mean night time vs `9.12 min` day; only `28.35%` of night orders finish under `10` minutes). Critically, night orders delivered on time record a **4.68%** refund incidence compared to **4.40%** on late deliveries—proving excess midnight refunds stem from store picking errors or cold-chain handling rather than courier delays. Demand also concentrates sharply between `00:00` and `01:59 IST` (`71.8%` of night volume), while `03:00–03:59` captures just `10.1%` (`2,963` orders) at the highest refund rate (`3.26%` GMV).

---

## 6. Sensitivity Scenarios & Methodological Limits

*(Scenario outputs below measure deterministic accounting sensitivities across the 8-week operational base, not predictive multi-month demand forecasts.)*

| Scenario (All Cities, 8-Week Scale, Primary Basis) | Orders | Store-Nights | Orders / Night | Variable CM / Ord | Net CM / Ord | Total Night CM |
|---|---:|---:|---:|---:|---:|---:|
| **Observed Baseline (Actual Blend)** | 29,343 | 896 | 32.7 | +₹45.87 | **−₹24.36** | **−₹714,893** |
| **Upside Reform (`₹25` fee, `2` hubs/city, `1.81%` refund, `-50%` NIGHT15, `-10%` vol)** | 26,409 | 448 | 58.9 | +₹61.43 | **+₹22.42** | **+₹591,954** |
| **Downside Stress (`₹0` fee, `₹64` rider, `3.5%` refund, `4` stores/city)** | 29,343 | 896 | 32.7 | +₹27.47 | **−₹42.76** | **−₹1,254,636** |

**What Available Evidence Cannot Establish:** (1) multi-quarter cohort retention or 12-month LTV beyond the 8-week trial span; (2) fixed vs hourly wage breakdown inside the `₹2,300/store-night` aggregate charge (so trimming `03:00–04:00` hours cannot be assumed to save 25% of fixed overhead without lease and shift-contract review); (3) SKU or category mix explaining the `₹100.22` smaller midnight basket; and (4) delivery-radius SLA impact if Gurugram and Hyderabad merge from `4` stores to `2` hubs.

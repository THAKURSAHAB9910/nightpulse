# NightPulse — Executive CFO Memo & Investigation Report
**Zippto Night Owl (00:00–04:00 IST) Profitability, Experimentation & Strategy Audit**

**Author:** Vishesh Tomar (`thakursahab9910`)  
**Repository:** https://github.com/THAKURSAHAB9910/nightpulse  
**Live Dashboard:** https://nightpulse.streamlit.app/ *(public, opens without login)*  
**Dataset Scope:** Zippto Night Owl v1.1 (`3 Aug – 22 Nov 2026 IST`, `16` weeks; Night launch `28 Sep 2026`)  

---

## Page 1 — Executive CFO Memorandum (1 Page)

**TO:** Chief Financial Officer & Executive Leadership, Zippto  
**FROM:** Vishesh Tomar, Data & Experimentation Lead  
**DATE:** 27 December 2026  
**SUBJECT:** Midnight-to-4 AM Launch Verdict — Fix Pricing & Dark-Store Footprint Rather Than Shutting Down  

### Bottom Line
After auditing all **340,249 raw order logs** (`316,981` cleaned delivered orders) and evaluating the **42,000-user free-delivery experiment**, the evidence lands squarely between Finance's concern and Growth's optimism. **Yes, late-night delivery is losing money today (`−₹24.36/order`, or `−₹714,893` over 8 weeks; `−₹34.44/order` if refunded perishables are 100% unrecovered).** However, shutting down midnight operations across all four cities—or continuing blanket free delivery—would leave profitable demand on the table.

### Three Facts That Resolve the CFO vs. Growth Debate
1. **Fulfillment isn't the problem; empty night-store hours in Tier-2 cities are.** Before dark-store overhead, night orders actually earn **+₹45.87/order** in variable contribution (`+₹35.79/order` under 1P refund sensitivity). What flips the P&L negative is **₹2,060,800 in fixed night store rent** (`16 stores × 56 nights × ₹2,300`), which adds **₹70.23/order** overall—and **₹101.80/order** in low-density Hyderabad.
2. **Free delivery created trial demand, eroded margin, and failed to build lasting habit.** In our randomized controlled trial (`₹0` fee vs `₹25` control across all `42,000` eligible users), waiving the delivery fee lifted 8-week night orders by **+14.85%** (`0.7467` vs `0.6501`, $p = 1.66 \times 10^{-10}$) without cannibalizing daytime orders (`+0.95%`, $p = 0.275$). Yet the weekly lift faded every month—from **+36.57% in Week 9 down to −0.03% by Week 16 ($p = 0.994$)**—while cutting variable margin per assigned user by **−33.13% (`−₹12.73/user`)**.
3. **At a standard ₹25 delivery fee, Bengaluru already works and Mumbai is one tweak away.** Paying `₹25` lifts Control variable margin to **+₹59.13/order**, cutting store break-even from `50.1` down to **~38.9 orders/store-night**. **Bengaluru (`44.96` orders/store-night)** clears that bar today (`+₹4.88/order` projected under Control demand), whereas **Hyderabad (`−₹54.67/order`)** and **Gurugram (`−₹53.49/order`)** run four half-empty night stores each.

### City Decision Matrix & Immediate Action Plan

| City | Night Orders / Store-Night | Observed CM/Ord (Primary / 1P) | Break-Even (@ ₹25 Fee) | Recommended Action |
|---|---:|---:|---:|---|
| **Bengaluru** | **44.96** | −₹4.69 / −₹15.06 | 39.1 | **Keep all 4 stores open; reinstate ₹25 fee** |
| **Mumbai** | **40.06** | −₹12.34 / −₹22.73 | 39.0 | **Reinstate ₹25 fee; trim promo drag** |
| **Gurugram** | 23.39 | −₹53.49 / −₹63.53 | 39.6 | **Consolidate 4 night stores → 2 central hubs** |
| **Hyderabad** | 22.59 | −₹54.67 / −₹63.64 | 37.6 | **Consolidate 4 night stores → 2 central hubs** |

- **This Week:** End blanket `₹0` free delivery and apply Zippto's `₹25` night delivery fee universally (keeping `NIGHT15` targeted at higher baskets).
- **Weeks 2–3:** Consolidate Gurugram and Hyderabad night coverage from `4` stores to `2` hub stores per city, halving Tier-2 store burn (`₹1.03M → ₹0.52M`).
- **Weeks 2–4:** Fix late-night picking and cold-chain defects driving the **2.72% night refund rate** (vs `1.81%` day), especially in `SHYD03` (`3.35%`) and `03:00–04:00` (`3.26%`).
- **Financial Impact (Sensitivity, Not Forecast):** Under a conservative reform scenario (`₹25` fee, `2` hubs/city, `1.81%` refund parity, `-50%` `NIGHT15` promo spend, and `-10%` volume adjustment), 8-week night margin swings from **−₹714,893** to **+₹591,954 (+₹22.42/order)**.

---

## 1. How We Cleaned the Data (And Four Traps We Caught)

Real operations logs rarely line up on the first `GROUP BY`. Before computing a single metric, we audited every file in `zippto_night_owl_v1.1.zip` inside DuckDB (`sql/01_clean_pipeline.sql`) and uncovered four data traps that would quietly skew naive queries:

| Cleaning Step | Rows Removed | Rows Left | What Would Go Wrong Without This Step |
|---|---:|---:|---|
| Raw `orders.csv` | — | **340,249** | Mixes `238,025` `app` rows (IST) with `102,224` `legacy_pos` rows (UTC `Z`). |
| Normalize UTC→IST & 13 city spellings, dedup `order_id` | −3,702 | **336,547** | Naive `drop_duplicates()` catches only `1,133` exact copies and misses `2,569` cross-system/spelling duplicates (`0` conflicts once normalized). |
| Exclude synthetic test traffic (`is_test = True`) | −900 | **335,647** | `917` raw `C_TEST_QA` / `T*` rows carry `₹1.00` GMV with up to `₹75` promo discounts. |
| Link & separate `-R` refund rows (`Oxxxxxxx-R`) | −10,005 | **325,642** | Every refund is timestamped **exactly +6 hours** after its parent delivery, misclassifying `4,303` refunds across Day/Night and `33` across Launch if unlinked. |
| Exclude `CANCELLED` rows (kept in audit table) | −8,661 | **316,981** | Leaves **316,981 clean delivered orders** with `0` orphan store/rider/customer keys. |

---

## 2. All 12 Competition Questions — Verified Answers

Every answer below runs verbatim from `sql/02_answer_12_questions.sql` against the cleaned DuckDB warehouse and is live-inspectable in NightPulse's **Evidence Desk**.

| # | Question | Verified Answer | Denominator / Basis & Key Context |
|---|---|---|---|
| **Q1** | Cleaned delivered orders across all 16 weeks | **316,981 delivered orders** | All unique non-test `DELIVERED` orders (`3 Aug – 22 Nov 2026 IST`). |
| **Q2** | Net GMV by city since launch, ranked | **#1 Bengaluru: ₹32,123,771.74**<br>**#2 Mumbai: ₹29,164,027.49**<br>**#3 Gurugram: ₹17,017,372.66**<br>**#4 Hyderabad: ₹16,815,852.52** | Clean delivered orders `>= 28 Sep 2026 00:00 IST` (`GMV − linked refunds`). Bengaluru & Mumbai drive `62.6%` of post-launch Net GMV. |
| **Q3** | Night order share since launch | **16.89%** (`29,343 / 173,726`) | `00:00–03:59 IST` share of all `173,726` post-launch delivered orders. |
| **Q4** | Night and day AOV (gross GMV) since launch | **Night: ₹475.08 \| Day: ₹575.30** | Night baskets sit `₹100.22` (`−17.4%`) below daytime baskets. |
| **Q5** | Night and day on-time delivery % | **Night: 80.31% \| Day: 66.58%** | `delivered_minutes <= promised_minutes` (`15 min` SLA at night vs `10 min` by day). |
| **Q6** | Night and day CM per order since launch | **Night: −₹24.36** (`1P: −₹34.44`)<br>**Day: +₹94.88** (`1P: +₹86.76`) | Primary `22%` Net-GMV basis; includes all `896` night store-nights (`₹2,060,800`). |
| **Q7** | City with most negative night CM per order | **Hyderabad** (**−₹54.67/order** primary; **−₹63.64** 1P) | Closely followed by Gurugram (`−₹53.49`); thin density inflates fixed rent to `₹101.80/order`. |
| **Q8** | Night repeat customer rate since launch | **85.72%** (`7,687 / 8,968`) | Active night shoppers with `2+` night orders in `8` weeks (descriptive cohort rate). |
| **Q9** | Night and day refund rates (refunded GMV % of GMV) | **Night: 2.72% \| Day: 1.81%** | Attributed by parent order (`4.62%` night vs `2.99%` day order incidence). |
| **Q10** | Duplicate order rows removed | **3,702 rows** | `1,133` exact copies + `2,569` cross-system/city-alias copies (`0` field conflicts). |
| **Q11** | Raw rows stamped in UTC | **102,224 rows** (`30.04%` of `340,249`) | Exact 1-to-1 match with `source_system = 'legacy_pos'` (`Z` suffix). |
| **Q12** | RCT night orders/user & % lift | **Free Delivery: 0.7467 \| Control: 0.6501**<br>**Lift: +14.85%** (`+0.0966/user`, $p = 1.66 \times 10^{-10}$) | Intention-to-Treat across all `42,000` assigned users (`21,098` vs `20,902`), keeping zero-order users. |

---

## 3. Unit Economics: Where Every Rupee Goes

Look closely at the per-order economics and a surprising story emerges: Zippto does **not** lose money delivering a late-night order—it loses money keeping four dark stores per city staffed through quiet hours.

| Per-Order Component (₹, Since Launch) | Night (`n = 29,343`) | Day (`n = 144,383`) | Night − Day Gap |
|---|---:|---:|---:|
| Gross Merchandise Value (AOV) | ₹475.08 | ₹575.30 | −₹100.22 |
| Gross Margin (`22%` of GMV) | +₹104.52 | +₹126.57 | −₹22.05 |
| Promo Discount Drag (`22%` of Discounts) | −₹2.39 | −₹2.58 | +₹0.19 |
| Refund Impact (`22%` of Refunded GMV) | −₹2.84 | −₹2.29 | −₹0.55 |
| Delivery Fee Collected | +₹11.58 | +₹15.00 | −₹3.42 |
| **Net Revenue per Order** | **₹110.87** | **₹136.70** | **−₹25.83** |
| Rider Expense (`₹58` Night vs `₹34.81` Day) | −₹58.00 | −₹34.81 | −₹23.19 |
| Packaging Expense | −₹7.00 | −₹7.00 | ₹0.00 |
| **Variable Contribution Margin** | **+₹45.87** | **+₹94.88** | **−₹49.02** |
| Night Store Fixed Cost (`896 × ₹2,300`) | −₹70.23 | ₹0.00 | −₹70.23 |
| **Net Contribution Margin (Primary Net-GMV)** | **−₹24.36** | **+₹94.88** | **−₹119.25** |
| *Sensitivity 1: 1P Unrecovered Refund (−100%)* | *−₹34.44* | *+₹86.76* | *−₹121.20* |
| *Sensitivity 2: Ex-Refund Delivered (0%)* | *−₹21.52* | *+₹97.17* | *−₹118.69* |

### Handling Refunds Without Double-Counting
Our **Primary Basis** integrates `cost_sheet.json` (`22%` of `GMV − discount + delivery fee`) cleanly with `questions.md` by reducing GMV by linked refunds (`0.22 × (GMV − Refund − Discount) + Delivery Fee`), avoiding subtracting refunds twice. Even under a strict **1P Perishable Sensitivity**—where Zippto writes off `100%` of refunded items (`0.22` margin + `0.78` unrecovered COGS)—the executive order of cities and strategic diagnosis stay unchanged (`−₹34.44` Night overall; Hyderabad worst at `−₹63.64`).

### Store-Night Cost Allocation & Zero-Order Protection
Fixed night overhead (`₹2,300`) is evaluated across the full Cartesian grid of `16 night-enabled stores × 56 post-launch dates = 896 store-nights` (`₹2,060,800` total, `₹515,200` per city). Although all `896` store-nights recorded at least `10` orders (`0` zero-order nights observed), building `store_night_grid` via `CROSS JOIN` ensures any future zero-order night still enters the fixed cost numerator (`test_zero_order_store_nights_included_in_grid_allocation`).

---

## 4. The Free-Delivery Experiment: Demand Without Payoff

On `28 September 2026`, all `42,000` customers were randomized at the `customer_id` level (`21,098` `free_delivery` vs `20,902` `control`) with clean baseline balance across city share ($\chi^2 p = 0.4925$) and pre-launch Weeks 1–8 activity (`3.408` vs `3.414` orders/user).

Preserving all zero-night-order users (`78.47%` treatment; `78.82%` control), the Intention-to-Treat readout tells a crisp two-part story:
- **Part 1 — Free delivery created real incremental demand:** Treatment averaged **0.7467** night orders/user vs **0.6501** in Control (**+14.85%** lift, 95% CI `[+10.0%, +19.7%]`, Welch $t = 6.39$, $p = 1.66 \times 10^{-10}$; Mann-Whitney $p = 8.95 \times 10^{-3}$). Day orders did not dip (`+0.95%`, $p = 0.275$), raising total orders **+3.17%** ($p = 1.16 \times 10^{-4}$). Across cities (Holm-Bonferroni adjusted), Mumbai (`+18.12%`, $p_{\text{holm}} = 8.2 \times 10^{-5}$), Gurugram (`+21.88%`, $p_{\text{holm}} = 4.4 \times 10^{-4}$), and Bengaluru (`+10.74%`, $p_{\text{holm}} = 0.011$) reached significance while Hyderabad (`+10.47%`, $p_{\text{holm}} = 0.056$) was borderline.
- **Part 2 — Why the subsidy failed financially:** Weekly lift decayed steadily from **+36.57% in Week 9** ($p = 5.6 \times 10^{-17}$) → **+27.19%** (W10) → **+12.05%–14.42%** (W11–W14) → **+7.47%** (W15, NS) → **−0.03% in Week 16 ($p = 0.994$)**. Worse, waiving the `₹25` delivery fee slashed variable contribution per assigned user by **−33.13%** (**₹25.71** vs **₹38.44**, $p = 7.31 \times 10^{-54}$).

---

## 5. Cities, Customers & Operational Findings

- **City Economics Diverge by Store Density:** Because fixed store rent is `₹515,200` in every city, **Bengaluru (`44.96` orders/store-night)** spreads rent to `₹51.16/order` (`−₹4.69` CM/order) while **Hyderabad (`22.59/night`)** bears `₹101.80/order` (`−₹54.67` CM/order). Under a Control-rate counterfactual where every user faces the `₹25` delivery fee at observed Control order rates, **Bengaluru turns positive at `+₹4.88/order`** while Mumbai narrows to `−₹3.71/order`.
- **Descriptive Repeat Engagement Is Not Causal Habit:** `85.72%` (`7,687 / 8,968`) of night shoppers placed `2+` night orders in 8 weeks, and `86.3%` (`7,740`) also shopped during the day. That shows strong early-adopter stickiness, **not** causal long-term retention—especially given Week 16 RCT convergence.
- **The SLA Illusion & True Refund Driver:** Night on-time rate (`80.31%`) beats daytime (`66.58%`) only because Zippto widened night `promised_minutes` from `10` to `15` (actual night speed averages `12.51 min` vs `9.12 min` day; only `28.35%` arrive within `10 min`). Meanwhile, night refunds (`4.62%` order incidence) happen **just as often on on-time orders (`4.68%`) as late ones (`4.40%`)**—pointing straight to picking accuracy and cold-chain quality rather than courier speed.
- **Midnight Concentration:** `71.8%` of night orders arrive between `00:00` and `01:59 IST`, while `03:00–03:59` accounts for just `10.1%` (`2,963` orders) alongside the highest refund rate (`3.26%` GMV).

---

## 6. NightShift Sensitivity Scenarios & Honest Limits

*(Note: Scenarios below are deterministic accounting sensitivities over the 8-week baseline, not predictive demand forecasts.)*

| Scenario (All Cities, 8-Week Scale, Primary Basis) | Orders | Store-Nights | Orders / Night | Net CM / Order | Total Night CM |
|---|---:|---:|---:|---:|---:|
| **Observed Baseline (Actual Blend)** | 29,343 | 896 | 32.7 | **−₹24.36** | **−₹714,893** |
| **Upside Reform (`₹25` fee, `2` hubs/city, `1.81%` refund, `-50%` `NIGHT15`, `-10%` vol)** | 26,409 | 448 | 58.9 | **+₹22.42** | **+₹591,954** |
| **Downside Stress (`₹0` fee, `₹64` rider, `3.5%` refund, `4` stores/city)** | 29,343 | 896 | 32.7 | **−₹42.76** | **−₹1,254,636** |

**What This Dataset Cannot Establish:** (1) multi-quarter retention or 12-month LTV beyond the 8-week post-launch window; (2) fixed vs hourly breakdown inside the `₹2,300/store-night` cost (so closing `03:00–04:00` cannot be assumed to save 25% of store rent without lease/shift validation); (3) SKU/category margin differences behind the `₹100.22` smaller night basket; and (4) catchment-radius SLA impacts of consolidating `4 → 2` Tier-2 dark stores.

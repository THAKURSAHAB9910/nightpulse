# NightPulse — Analytical & Statistical Methodology

This document defines the exact rules, formulas, join keys, and statistical methods powering NightPulse.

---

## 1. Temporal & Classification Definitions

| Concept | Rule | Boundary Verification |
|---|---|---|
| **Timezone Normalization** | `legacy_pos` timestamps (`...Z`) are parsed as UTC and converted to `Asia/Kolkata` (`+05:30`). `app` timestamps are already `Asia/Kolkata`. | `0` conflicts on cross-system duplicate `order_id`s after conversion; `0` pre-launch orders in `00:00–03:59 IST`. |
| **Since Launch** | `created_at_ist >= '2026-09-28 00:00:00'` (Weeks 9–16, `56` calendar days: `2026-09-28` through `2026-11-22`). | Pre-launch spans Weeks 1–8 (`2026-08-03` through `2026-09-27`, `56` days). |
| **Night Window** | `EXTRACT(HOUR FROM created_at_ist) IN (0, 1, 2, 3)` (`00:00:00` to `03:59:59 IST`). | `1` order at `00:00:00`; `0` orders at `04:00:00` or in hours `04–05`. |
| **Day Window** | All hours outside `00:00–03:59 IST` (observed orders fall in `06:00–23:59 IST`). | All day orders carry `promised_minutes = 10`; all night orders carry `promised_minutes = 15`. |
| **On-Time Delivery** | `delivered_minutes <= promised_minutes` on cleaned `DELIVERED` orders. | Both SLA targets (`10` min day, `15` min night) are tracked explicitly alongside a 10-min-equivalent diagnostic for night. |

---

## 2. Refund Attribution & Financial Accounting

### 2.1 Parent-Order Linkage
Every `REFUNDED` row (`Oxxxxxxx-R`) is matched via `REPLACE(order_id, '-R', '')` to its parent `DELIVERED` order (`Oxxxxxxx`). Refund value (`refund_abs = -gmv_refund >= 0`) inherits the **parent order's** `created_at_ist`, `city_clean`, `is_night`, `since_launch`, and `store_id`.

### 2.2 Contribution Margin Methodology (Primary vs Sensitivity)

| Component | Formula / Source |
|---|---|
| **Net GMV** | $\text{GMV} - \text{Refund}$ |
| **Primary Net Revenue (Net-GMV Commission Basis)** | $0.22 \times (\text{GMV} - \text{Refund} - \text{Discount}) + \text{Delivery Fee}$ |
| **Rider Cost** | Joined on `EXTRACT(HOUR FROM created_at_ist)` to `cost_rider_by_hour.csv` (`₹58` for hours `0–3`, `₹42` for `4–5, 22–23`, `₹34` for `6–21`). |
| **Packaging Cost** | `₹7.00` per delivered order (`cost_sheet.json`). |
| **Night Store Operating Cost** | `₹2,300.00` per `night_enabled = True` store per calendar night since `2026-09-28`. |

**Why Primary Basis = Net-GMV Commission Basis (No Double-Counting):**  
`cost_sheet.json` specifies `Net revenue = 22% of (GMV - discount) + delivery fee`, while `REFUNDED` rows carry negative `gmv` and `0` for `discount` and `delivery_fee`. Replacing `GMV` with `Net GMV = GMV - Refund` integrates refunds cleanly into the `22%` commission base without subtracting refunds twice.

**Sensitivity Basis 1 — 1P Unrecovered Inventory Loss Basis:**  
If Zippto operates a 1P dark-store inventory model where refunded perishable groceries cannot be resold, Zippto absorbs both the `22%` lost margin and `78%` unrecovered COGS (`100%` of `Refund`):
$$\text{CM}_{\text{1P}} = 0.22 \times (\text{GMV} - \text{Discount}) + \text{Delivery Fee} - \text{Refund} - \text{Rider Cost} - ₹7 - \text{Night Store Cost}$$
Notice $\text{CM}_{\text{1P}} = \text{CM}_{\text{Primary}} - 0.78 \times \text{Refund}$ — zero double-counting of the `0.22` margin component.

**Sensitivity Basis 2 — Ex-Refund Delivered Basis:**  
Evaluates `0.22 * (GMV - Discount) + Delivery Fee` without deducting refunds (`CM_Primary + 0.22 * Refund`).

### 2.3 Store-Night Cost Allocation Grain
- **Population:** Full Cartesian product of `stores WHERE night_enabled = TRUE` (`16` stores: `4` per city) $\times$ all `56` post-launch calendar dates (`2026-09-28` .. `2026-11-22`) = **`896` store-nights** (`224` per city).
- **Zero-Order Treatment:** Every store-night incurs `₹2,300` regardless of whether orders > 0 (`Total Fixed Night Store Cost = 896 * 2,300 = ₹2,060,800`). At order grain, a store-night's `₹2,300` is allocated evenly across its night orders (`2,300 / store_night_orders`), and any zero-order store-night adds `₹2,300` directly to the city/segment cost numerator while adding `0` to the order denominator.
- **Reconciliation Check:** `SUM(allocated_order_store_cost) + SUM(zero_order_store_night_cost) == COUNT(night_enabled_stores) * COUNT(post_launch_nights) * 2300.0`.

---

## 3. Randomized Experiment Statistical Methodology

- **Design & Unit:** User-level RCT (`customer_id`), assigned on `2026-09-28` (`free_delivery`: `n = 21,098`; `control`: `n = 20,902`).
- **Intention-to-Treat (ITT) Denominator:** All `42,000` eligible assigned users, preserving all zero-night-order users (`~78.6%` of users). Never conditioned on redemption or ordering.
- **Hypothesis Tests & Uncertainty:**
  - Two-sided **Welch's t-test** (unequal variances) on user-level outcomes (`night_orders`, `day_orders`, `total_orders`, `any_night`, `repeat_night`, `night_gmv`, `var_cm`).
  - **Non-parametric Mann-Whitney U** and **Poisson / Negative-Binomial rate ratio** checks as distributional sensitivity for zero-inflated counts.
  - **95% Confidence Intervals:** Normal/t-interval on absolute lift $\Delta = \bar{Y}_T - \bar{Y}_C$, and **Delta-method** 95% CI on relative lift $(\bar{Y}_T / \bar{Y}_C - 1) \times 100\%$.
- **Subgroup & Multiple-Comparison Control:** City-level (4 tests) and week-by-week (8 tests) heterogeneity analyses adjust p-values using **Holm-Bonferroni** (FWER) and **Benjamini-Hochberg** (FDR).
- **Causal Scope Boundary:** Experiment isolates the causal effect of **waiving the ₹25 night delivery fee** relative to a ₹25 fee (conditional on night launch). It does **not** randomize night-store availability itself (pre- vs post-launch night volume is observational/before-after).

---

## 4. City Opportunity Matrix Methodology

Rather than an opaque composite score, the City Opportunity Matrix presents all **8 normalized operational, financial, and experimental KPIs** side-by-side and computes an explicitly transparent, sensitivity-tested **Normalized Margin & Scale Readiness Index** using min-max or benchmark-anchored weights documented directly in code and UI—with interactive weight sliders so decision-makers can verify that city rankings (**Bengaluru > Mumbai >> Gurugram ≈ Hyderabad**) are invariant across reasonable weighting schemes.

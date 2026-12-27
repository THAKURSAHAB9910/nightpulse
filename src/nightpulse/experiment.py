"""Randomized controlled experiment analysis: ITT, balance, CIs, multiplicity, decay."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

from .pipeline import get_connection


def _welch_comparison(trt: np.ndarray, ctrl: np.ndarray) -> dict[str, float]:
    """Compute Intention-to-Treat absolute & relative lift, 95% CIs, Welch t, and Mann-Whitney U."""
    n_t = len(trt)
    n_c = len(ctrl)
    mean_t = float(np.mean(trt))
    mean_c = float(np.mean(ctrl))
    var_t = float(np.var(trt, ddof=1))
    var_c = float(np.var(ctrl, ddof=1))

    diff = mean_t - mean_c
    se_diff = math.sqrt(var_t / n_t + var_c / n_c)
    # Welch-Satterthwaite degrees of freedom
    num = (var_t / n_t + var_c / n_c) ** 2
    den = ((var_t / n_t) ** 2) / (n_t - 1) + ((var_c / n_c) ** 2) / (n_c - 1)
    df_welch = num / den if den > 0 else float(n_t + n_c - 2)
    t_crit = float(stats.t.ppf(0.975, df=df_welch))
    ci_abs_low = diff - t_crit * se_diff
    ci_abs_high = diff + t_crit * se_diff

    t_stat, p_val = stats.ttest_ind(trt, ctrl, equal_var=False)
    _, mw_p = stats.mannwhitneyu(trt, ctrl, alternative="two-sided")

    if mean_c != 0.0:
        rel_lift_pct = (mean_t / mean_c - 1.0) * 100.0
        rel_se = math.sqrt(
            (var_t / n_t) / (mean_c ** 2) + (mean_t ** 2) * (var_c / n_c) / (mean_c ** 4)
        )
        ci_rel_low = rel_lift_pct - t_crit * rel_se * 100.0
        ci_rel_high = rel_lift_pct + t_crit * rel_se * 100.0
    else:
        rel_lift_pct = float("nan")
        ci_rel_low = float("nan")
        ci_rel_high = float("nan")

    pooled_sd = math.sqrt(((n_t - 1) * var_t + (n_c - 1) * var_c) / (n_t + n_c - 2))
    cohens_d = diff / pooled_sd if pooled_sd > 0 else 0.0

    return {
        "n_treatment": n_t,
        "n_control": n_c,
        "mean_treatment": mean_t,
        "mean_control": mean_c,
        "std_treatment": math.sqrt(var_t),
        "std_control": math.sqrt(var_c),
        "absolute_lift": diff,
        "se_diff": se_diff,
        "ci_abs_low": ci_abs_low,
        "ci_abs_high": ci_abs_high,
        "relative_lift_pct": rel_lift_pct,
        "ci_rel_low_pct": ci_rel_low,
        "ci_rel_high_pct": ci_rel_high,
        "t_stat": float(t_stat),
        "p_value": float(p_val),
        "mann_whitney_p": float(mw_p),
        "cohens_d": float(cohens_d),
    }


def _adjust_pvalues(p_values: list[float]) -> tuple[list[float], list[float]]:
    """Return Holm-Bonferroni FWER-adjusted and Benjamini-Hochberg FDR-adjusted p-values."""
    m = len(p_values)
    if m == 0:
        return [], []
    order = np.argsort(p_values)
    sorted_p = np.asarray(p_values)[order]

    # Holm-Bonferroni step-down
    holm_sorted = np.empty(m, dtype=float)
    running_max = 0.0
    for i in range(m):
        val = min(1.0, (m - i) * sorted_p[i])
        running_max = max(running_max, val)
        holm_sorted[i] = running_max
    holm = np.empty(m, dtype=float)
    holm[order] = holm_sorted

    # Benjamini-Hochberg step-up
    bh_sorted = np.empty(m, dtype=float)
    running_min = 1.0
    for i in range(m - 1, -1, -1):
        val = min(1.0, (m / (i + 1)) * sorted_p[i])
        running_min = min(running_min, val)
        bh_sorted[i] = running_min
    bh = np.empty(m, dtype=float)
    bh[order] = bh_sorted

    return holm.tolist(), bh.tolist()


def _load_experiment_users() -> pd.DataFrame:
    con = get_connection(read_only=True)
    try:
        return con.execute("SELECT * FROM experiment_users").fetchdf()
    finally:
        con.close()


def get_experiment_overview() -> dict[str, Any]:
    """Return randomization verification, primary ITT test, and spillover/profit outcomes."""
    users = _load_experiment_users()
    trt = users[users["experiment_group"] == "free_delivery"]
    ctrl = users[users["experiment_group"] == "control"]

    primary = _welch_comparison(
        trt["night_orders"].to_numpy(dtype=float),
        ctrl["night_orders"].to_numpy(dtype=float),
    )

    # Secondary ITT outcomes across all 42,000 assigned users
    secondary_specs = [
        ("night_orders", "Night Orders / User (Primary ITT)"),
        ("any_night_order", "Night Adoption Rate (% >= 1 Night Order)"),
        ("repeat_night_order", "Population Night Repeat Rate (% >= 2 Orders)"),
        ("day_orders", "Day Orders / User (Cannibalization Check)"),
        ("total_post_orders", "Total Orders / User (Night + Day)"),
        ("night_gmv", "Night Gross GMV / Assigned User (₹)"),
        ("night_var_cm_primary", "Night Variable CM / Assigned User — Primary (₹)"),
        ("night_var_cm_1p", "Night Variable CM / Assigned User — 1P Sensitivity (₹)"),
    ]
    secondary_rows = []
    pvals = []
    for col, label in secondary_specs:
        res = _welch_comparison(
            trt[col].to_numpy(dtype=float),
            ctrl[col].to_numpy(dtype=float),
        )
        pvals.append(res["p_value"])
        secondary_rows.append({"metric_key": col, "Outcome": label, **res})

    holm, bh = _adjust_pvalues(pvals)
    for row, hp, bp in zip(secondary_rows, holm, bh):
        row["p_holm"] = hp
        row["p_bh_fdr"] = bp

    # Verify delivery fee compliance and order-level descriptive comparison
    con = get_connection(read_only=True)
    try:
        compliance = con.execute(
            """
            SELECT
                day_part,
                experiment_group,
                COUNT(*) AS orders,
                MIN(delivery_fee) AS min_fee,
                MAX(delivery_fee) AS max_fee,
                AVG(delivery_fee) AS avg_fee
            FROM clean_delivered_orders
            WHERE since_launch = TRUE
            GROUP BY day_part, experiment_group
            ORDER BY day_part DESC, experiment_group
            """
        ).fetchdf()
        unique_check = con.execute(
            """
            SELECT
                COUNT(*) AS total_rows,
                COUNT(DISTINCT customer_id) AS unique_users,
                COUNT(DISTINCT assigned_at) AS distinct_assign_dates
            FROM raw_experiment_assignment
            """
        ).fetchdf().iloc[0]
    finally:
        con.close()

    return {
        "randomization_unit": "customer_id",
        "total_assigned_users": int(unique_check["total_rows"]),
        "unique_assigned_users": int(unique_check["unique_users"]),
        "assignment_duplicates": int(unique_check["total_rows"] - unique_check["unique_users"]),
        "distinct_assign_dates": int(unique_check["distinct_assign_dates"]),
        "zero_night_order_users_treatment": int((trt["night_orders"] == 0).sum()),
        "zero_night_order_users_control": int((ctrl["night_orders"] == 0).sum()),
        "zero_night_order_share_treatment_pct": float((trt["night_orders"] == 0).mean() * 100.0),
        "zero_night_order_share_control_pct": float((ctrl["night_orders"] == 0).mean() * 100.0),
        "total_night_orders_treatment": int(trt["night_orders"].sum()),
        "total_night_orders_control": int(ctrl["night_orders"].sum()),
        "primary_itt": primary,
        "secondary_outcomes": pd.DataFrame(secondary_rows),
        "delivery_fee_compliance": compliance,
    }


def get_balance_diagnostics() -> dict[str, Any]:
    """Check pre-launch baseline balance (Weeks 1-8 orders, GMV, city split, signup tenure)."""
    users = _load_experiment_users()
    users["signup_days_before_launch"] = (
        pd.Timestamp("2026-09-28") - pd.to_datetime(users["signup_date"])
    ).dt.days
    trt = users[users["experiment_group"] == "free_delivery"]
    ctrl = users[users["experiment_group"] == "control"]

    balance_rows = []
    for col, label in [
        ("pre_orders", "Pre-Launch Orders / User (W1–W8)"),
        ("pre_gmv", "Pre-Launch GMV / User (W1–W8, ₹)"),
        ("signup_days_before_launch", "Account Tenure at Launch (Days)"),
    ]:
        res = _welch_comparison(trt[col].to_numpy(dtype=float), ctrl[col].to_numpy(dtype=float))
        pooled_sd = math.sqrt((res["std_treatment"] ** 2 + res["std_control"] ** 2) / 2.0)
        smd = res["absolute_lift"] / pooled_sd if pooled_sd > 0 else 0.0
        balance_rows.append(
            {
                "Baseline Covariate": label,
                "Free Delivery Mean": round(res["mean_treatment"], 4),
                "Control Mean": round(res["mean_control"], 4),
                "Difference": round(res["absolute_lift"], 4),
                "SMD": round(smd, 4),
                "p_value": round(res["p_value"], 4),
            }
        )

    city_ct = pd.crosstab(users["city"], users["experiment_group"])
    chi2, chi_p, _, _ = stats.chi2_contingency(city_ct)
    city_share = pd.crosstab(users["city"], users["experiment_group"], normalize="index") * 100.0

    return {
        "covariate_balance": pd.DataFrame(balance_rows),
        "city_allocation_counts": city_ct.reset_index(),
        "city_allocation_pct": city_share.round(2).reset_index(),
        "city_chi2": float(chi2),
        "city_chi2_p_value": float(chi_p),
    }


def get_subgroup_heterogeneity() -> dict[str, pd.DataFrame]:
    """Compute city-level and pre-launch engagement tier ITT lifts with multiple-comparison correction."""
    users = _load_experiment_users()

    city_rows = []
    for city, grp in users.groupby("city"):
        t = grp.loc[grp["experiment_group"] == "free_delivery", "night_orders"].to_numpy(dtype=float)
        c = grp.loc[grp["experiment_group"] == "control", "night_orders"].to_numpy(dtype=float)
        res = _welch_comparison(t, c)
        city_rows.append({"City": city, **res})
    city_df = pd.DataFrame(city_rows)
    holm_c, bh_c = _adjust_pvalues(city_df["p_value"].tolist())
    city_df["p_holm"] = holm_c
    city_df["p_bh_fdr"] = bh_c

    # Pre-launch engagement segments (baseline covariate -> valid subgroup!)
    bins = [-1, 0, 2, 5, 1000]
    labels = ["0 Pre-Orders", "1–2 Pre-Orders", "3–5 Pre-Orders", "6+ Pre-Orders"]
    users["pre_tier"] = pd.cut(users["pre_orders"], bins=bins, labels=labels)
    tier_rows = []
    for tier in labels:
        grp = users[users["pre_tier"] == tier]
        t = grp.loc[grp["experiment_group"] == "free_delivery", "night_orders"].to_numpy(dtype=float)
        c = grp.loc[grp["experiment_group"] == "control", "night_orders"].to_numpy(dtype=float)
        res = _welch_comparison(t, c)
        tier_rows.append({"Pre-Launch Activity Tier": tier, **res})
    tier_df = pd.DataFrame(tier_rows)
    holm_t, bh_t = _adjust_pvalues(tier_df["p_value"].tolist())
    tier_df["p_holm"] = holm_t
    tier_df["p_bh_fdr"] = bh_t

    return {"by_city": city_df, "by_pre_launch_tier": tier_df}


def get_weekly_experiment_trajectory() -> pd.DataFrame:
    """Track treatment vs control night orders/user across Weeks 9–16 (novelty decay test)."""
    users = _load_experiment_users()[["customer_id", "experiment_group"]]
    con = get_connection(read_only=True)
    try:
        wk_orders = con.execute(
            """
            SELECT
                week_num,
                customer_id,
                COUNT(*) AS night_orders
            FROM clean_delivered_orders
            WHERE since_launch = TRUE AND is_night = TRUE
            GROUP BY week_num, customer_id
            """
        ).fetchdf()
    finally:
        con.close()

    rows = []
    for wk in range(9, 17):
        sub = wk_orders[wk_orders["week_num"] == wk][["customer_id", "night_orders"]]
        merged = users.merge(sub, on="customer_id", how="left")
        merged["night_orders"] = merged["night_orders"].fillna(0.0)
        t = merged.loc[merged["experiment_group"] == "free_delivery", "night_orders"].to_numpy(dtype=float)
        c = merged.loc[merged["experiment_group"] == "control", "night_orders"].to_numpy(dtype=float)
        res = _welch_comparison(t, c)
        rows.append({"week_num": wk, "launch_week": wk - 8, **res})

    df = pd.DataFrame(rows)
    holm, bh = _adjust_pvalues(df["p_value"].tolist())
    df["p_holm"] = holm
    df["p_bh_fdr"] = bh
    return df

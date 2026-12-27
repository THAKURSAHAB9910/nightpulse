"""Sections C (Experiment Lab) and D (City Opportunity Matrix)."""

from __future__ import annotations

import streamlit as st

from nightpulse.cities import DEFAULT_OPPORTUNITY_WEIGHTS, compute_city_opportunity_matrix
from nightpulse.experiment import (
    get_balance_diagnostics,
    get_experiment_overview,
    get_subgroup_heterogeneity,
    get_weekly_experiment_trajectory,
)
from ui.charts import (
    chart_city_opportunity_matrix,
    chart_experiment_city_forest,
    chart_experiment_lift_and_decay,
)
from ui.illustrations import render_cities_illustration, render_experiment_illustration
from ui.theme import PALETTE, render_kpi_card, render_section_header


def render_experiment_lab() -> None:
    """Section C: Experiment Lab (Primary Analytical Differentiator)."""
    render_section_header(
        "Section C • Causal Inference & RCT Audit",
        "Experiment Lab",
        "Intention-to-Treat analysis of the 42,000-user randomized free-delivery waiver (₹0 vs. ₹25 night delivery fee).",
    )
    render_experiment_illustration()

    ov = get_experiment_overview()
    p = ov["primary_itt"]
    bal = get_balance_diagnostics()
    weekly = get_weekly_experiment_trajectory()
    subgroups = get_subgroup_heterogeneity()

    st.markdown(
        f"""
        <div class="np-callout">
            <strong>Causal Verdict — Incremental Demand Proven, Commercial Value & Long-Term Habit Refuted:</strong>
            Randomization occurred at the <strong>{ov['randomization_unit']}</strong> level
            (<strong>{ov['unique_assigned_users']:,}</strong> unique users, <strong>{ov['assignment_duplicates']}</strong> assignment duplicates,
            city balance χ² p = <strong>{bal['city_chi2_p_value']:.4f}</strong>). Preserving all zero-order users
            (<strong>{ov['zero_night_order_share_treatment_pct']:.1f}%</strong> treatment /
            <strong>{ov['zero_night_order_share_control_pct']:.1f}%</strong> control), free delivery lifted 8-week night orders by
            <strong>+{p['relative_lift_pct']:.2f}%</strong> (p = <strong>{p['p_value']:.2e}</strong>) without day cannibalization.
            <strong>However</strong>, weekly lift decayed monotonically from <strong>+36.57% in Week 9</strong> to
            <strong>−0.03% in Week 16 (p = 0.994)</strong> while cutting variable CM per assigned user by <strong>−33.13%</strong>.
        </div>
        """,
        unsafe_allow_html=True,
    )

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card(
            "Free Delivery vs Control",
            f"{p['mean_treatment']:.4f} vs {p['mean_control']:.4f}",
            f"{ov['total_night_orders_treatment']:,} / {p['n_treatment']:,} vs {ov['total_night_orders_control']:,} / {p['n_control']:,} users",
            PALETTE["blue"],
        )
    with k2:
        render_kpi_card(
            "Relative Lift (95% Delta CI)",
            f"+{p['relative_lift_pct']:.2f}%",
            f"CI: [+{p['ci_rel_low_pct']:.2f}%, +{p['ci_rel_high_pct']:.2f}%] | Abs: +{p['absolute_lift']:.4f}",
            PALETTE["teal"],
        )
    with k3:
        render_kpi_card(
            "Statistical Evidence",
            f"t = {p['t_stat']:.2f} (p = {p['p_value']:.2e})",
            f"Mann-Whitney p = {p['mann_whitney_p']:.2e} | Cohen d = {p['cohens_d']:.4f}",
            PALETTE["green"],
        )
    with k4:
        render_kpi_card(
            "Variable CM / User Impact",
            "−₹12.73 (−33.13%)",
            "₹25.71 free delivery vs ₹38.44 control (p = 7.3e-54)",
            PALETTE["red"],
        )

    st.plotly_chart(chart_experiment_lift_and_decay(weekly), width="stretch")

    tab_itt, tab_sub, tab_bal = st.tabs(
        ["ITT Outcomes & Spillover", "Subgroup Heterogeneity (Multiple-Testing Corrected)", "Balance & Protocol Verification"]
    )

    with tab_itt:
        sec = ov["secondary_outcomes"][
            [
                "Outcome", "mean_control", "mean_treatment", "absolute_lift",
                "relative_lift_pct", "p_value", "p_holm", "p_bh_fdr",
            ]
        ].copy()
        sec.columns = ["Outcome (All 42,000 Users)", "Control Mean", "Free Delivery Mean", "Abs Lift", "Rel Lift (%)", "Raw p", "Holm p", "BH FDR p"]
        st.dataframe(
            sec.style.format(
                {
                    "Control Mean": "{:.4f}",
                    "Free Delivery Mean": "{:.4f}",
                    "Abs Lift": "{:+.4f}",
                    "Rel Lift (%)": "{:+.2f}%",
                    "Raw p": "{:.3e}",
                    "Holm p": "{:.3e}",
                    "BH FDR p": "{:.3e}",
                }
            ),
            width="stretch",
            hide_index=True,
        )
        st.caption(
            "Because day orders slightly increased (+0.95%, p = 0.275) alongside night orders (+14.86%, p = 1.66e-10), "
            "total post-launch orders rose +3.17% (p = 1.16e-04)—ruling out pure day-to-night cannibalization."
        )

    with tab_sub:
        sub_choice = st.radio(
            "Inspect Subgroup Dimension (Baseline Pre-Treatment Covariates Only)",
            ["By City (4 comparisons)", "By Pre-Launch Order Tier (4 comparisons)"],
            horizontal=True,
            key="exp_sub_choice",
        )
        if sub_choice.startswith("By City"):
            cdf = subgroups["by_city"]
            c_left, c_right = st.columns([1.1, 1.2])
            with c_left:
                st.plotly_chart(chart_experiment_city_forest(cdf), width="stretch")
            with c_right:
                show = cdf[["City", "n_control", "n_treatment", "mean_control", "mean_treatment", "relative_lift_pct", "p_value", "p_holm", "p_bh_fdr"]].copy()
                show.columns = ["City", "n Ctrl", "n Trt", "Ctrl", "Trt", "Lift %", "Raw p", "Holm p", "BH FDR p"]
                st.dataframe(
                    show.style.format(
                        {
                            "n Ctrl": "{:,}", "n Trt": "{:,}",
                            "Ctrl": "{:.4f}", "Trt": "{:.4f}", "Lift %": "{:+.2f}%",
                            "Raw p": "{:.4g}", "Holm p": "{:.4g}", "BH FDR p": "{:.4g}",
                        }
                    ),
                    width="stretch",
                    hide_index=True,
                )
        else:
            tdf = subgroups["by_pre_launch_tier"]
            show = tdf[["Pre-Launch Activity Tier", "n_control", "n_treatment", "mean_control", "mean_treatment", "relative_lift_pct", "p_value", "p_holm", "p_bh_fdr"]].copy()
            show.columns = ["Pre-Launch Tier", "n Ctrl", "n Trt", "Ctrl", "Trt", "Lift %", "Raw p", "Holm p", "BH FDR p"]
            st.dataframe(
                show.style.format(
                    {
                        "n Ctrl": "{:,}", "n Trt": "{:,}",
                        "Ctrl": "{:.4f}", "Trt": "{:.4f}", "Lift %": "{:+.2f}%",
                        "Raw p": "{:.4g}", "Holm p": "{:.4g}", "BH FDR p": "{:.4g}",
                    }
                ),
                width="stretch",
                hide_index=True,
            )

    with tab_bal:
        b1, b2 = st.columns(2)
        with b1:
            st.markdown("##### Pre-Launch Baseline Covariate Balance (Weeks 1–8)")
            st.dataframe(bal["covariate_balance"], width="stretch", hide_index=True)
            st.markdown("##### City Allocation Split (%)")
            st.dataframe(bal["city_allocation_pct"], width="stretch", hide_index=True)
        with b2:
            st.markdown("##### Treatment Fee Compliance Check (Post-Launch)")
            st.dataframe(ov["delivery_fee_compliance"], width="stretch", hide_index=True)
            st.markdown("##### Weekly Trajectory (Weeks 9–16)")
            wk_show = weekly[["launch_week", "mean_control", "mean_treatment", "relative_lift_pct", "p_value", "p_holm"]].copy()
            wk_show.columns = ["Launch Wk", "Ctrl", "Trt", "Lift %", "Raw p", "Holm p"]
            st.dataframe(
                wk_show.style.format({"Ctrl": "{:.4f}", "Trt": "{:.4f}", "Lift %": "{:+.2f}%", "Raw p": "{:.3e}", "Holm p": "{:.3e}"}),
                width="stretch",
                hide_index=True,
            )


def render_city_opportunity_matrix() -> None:
    """Section D: City Opportunity Matrix."""
    render_section_header(
        "Section D • Geographic Capital Allocation",
        "City Opportunity Matrix",
        "Comparing Bengaluru, Mumbai, Gurugram, and Hyderabad across density, unit economics, operational quality, and experiment sensitivity.",
    )
    render_cities_illustration()

    with st.expander("Transparent Opportunity Score Weights (Adjust to Test Ranking Sensitivity)", expanded=False):
        wc1, wc2, wc3, wc4 = st.columns(4)
        with wc1:
            w_econ = st.slider("Unit Economics Weight", 0.0, 1.0, DEFAULT_OPPORTUNITY_WEIGHTS["unit_economics"], 0.05, key="w_econ")
        with wc2:
            w_dens = st.slider("Store Density Weight", 0.0, 1.0, DEFAULT_OPPORTUNITY_WEIGHTS["demand_density"], 0.05, key="w_dens")
        with wc3:
            w_scale = st.slider("Net GMV Scale Weight", 0.0, 1.0, DEFAULT_OPPORTUNITY_WEIGHTS["scale_gmv"], 0.05, key="w_scale")
        with wc4:
            w_ops = st.slider("Ops Quality Weight", 0.0, 1.0, DEFAULT_OPPORTUNITY_WEIGHTS["operational_quality"], 0.05, key="w_ops")
        if w_econ + w_dens + w_scale + w_ops == 0:
            st.warning("All weights set to zero; reverting to equal weights.")
            weights = {"unit_economics": 0.25, "demand_density": 0.25, "scale_gmv": 0.25, "operational_quality": 0.25}
        else:
            weights = {"unit_economics": w_econ, "demand_density": w_dens, "scale_gmv": w_scale, "operational_quality": w_ops}
        st.caption(
            "Methodology: Each pillar is min-max scaled [0–100] across the 4 cities and combined via normalized weights above. "
            "Because Bengaluru leads in unit economics, density, and GMV, it ranks #1 under virtually all non-degenerate weighting schemes."
        )

    city_df = compute_city_opportunity_matrix(weights=weights)

    c_left, c_right = st.columns([1.25, 1.0])
    with c_left:
        st.plotly_chart(chart_city_opportunity_matrix(city_df), width="stretch")
    with c_right:
        st.markdown("#### Strategic Stance by City")
        for row in city_df.itertuples():
            badge_cls = "np-callout-green" if row.night_cm_per_order_primary > -10 else ("np-callout-amber" if row.night_cm_per_order_primary > -25 else "np-callout-red")
            st.markdown(
                f"""
                <div class="{badge_cls}">
                    <strong>#{city_df.index[city_df['city']==row.city][0] + 1} {row.city}</strong> — Score <strong>{row.opportunity_index:.1f}</strong> | <em>{row.recommended_stance}</em><br/>
                    <span style="font-size:0.86rem;">
                        Night CM: <strong>₹{row.night_cm_per_order_primary:+.2f}/order</strong> (1P: ₹{row.night_cm_per_order_1p:+.2f}) •
                        Density: <strong>{row.orders_per_store_night:.1f}</strong> vs <strong>{row.breakeven_orders_at_25_fee:.1f}</strong> break-even (@₹25 fee) •
                        Control-only projected CM: <strong>₹{(row.ctrl_var_cm_per_order * (row.orders_per_store_night * 0.92) - 2300) / (row.orders_per_store_night * 0.92):+.2f}</strong>
                    </span>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("#### Complete 4-City Analytical Comparison")
    table_cols = [
        "city", "night_orders", "orders_per_store_night", "total_net_gmv_since_launch",
        "night_net_gmv", "night_cm_per_order_primary", "night_cm_per_order_1p",
        "fixed_store_cost_per_order", "breakeven_orders_at_25_fee", "night_refund_rate_pct",
        "night_on_time_pct", "exp_lift_pct", "opportunity_index", "recommended_stance",
    ]
    disp = city_df[table_cols].copy()
    disp.columns = [
        "City", "Night Orders", "Orders/Night", "Total Net GMV (₹)", "Night Net GMV (₹)",
        "Night CM/Ord (₹)", "1P CM/Ord (₹)", "Store Cost/Ord (₹)", "BE Orders (@₹25)",
        "Refund %", "On-Time %", "RCT Lift %", "Index", "Recommended Stance",
    ]
    st.dataframe(
        disp.style.format(
            {
                "Night Orders": "{:,}",
                "Orders/Night": "{:.1f}",
                "Total Net GMV (₹)": "₹{:,.0f}",
                "Night Net GMV (₹)": "₹{:,.0f}",
                "Night CM/Ord (₹)": "₹{:+,.2f}",
                "1P CM/Ord (₹)": "₹{:+,.2f}",
                "Store Cost/Ord (₹)": "₹{:,.2f}",
                "BE Orders (@₹25)": "{:.1f}",
                "Refund %": "{:.2f}%",
                "On-Time %": "{:.2f}%",
                "RCT Lift %": "{:+.2f}%",
                "Index": "{:.1f}",
            }
        ),
        width="stretch",
        hide_index=True,
    )

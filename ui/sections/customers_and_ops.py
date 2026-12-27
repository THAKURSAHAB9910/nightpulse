"""Sections E (Customer Behaviour) and F (Operations Intelligence)."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from nightpulse.customers import get_customer_analysis
from nightpulse.operations import get_operations_intelligence
from ui.charts import chart_customer_frequency, chart_hourly_cost_and_volume
from ui.illustrations import render_customers_illustration, render_operations_illustration
from ui.theme import PALETTE, render_kpi_card, render_section_header, style_plotly_fig


def render_customer_behaviour() -> None:
    """Section E: Customer Behaviour."""
    render_section_header(
        "Section E • Demand & Cohort Investigation",
        "Customer Behaviour",
        "Repeat engagement, night order frequency distributions, and pre-launch customer overlap—separating descriptive behaviour from causal claims.",
    )
    render_customers_illustration()

    cust = get_customer_analysis()

    st.markdown(
        """
        <div class="np-callout-amber">
            <strong>Descriptive vs. Causal Boundary:</strong> The <strong>85.72%</strong> night repeat rate
            (7,687 / 8,968 active night customers placing 2+ night orders within 8 weeks) shows strong repeat ordering among adopters,
            but is an <strong>observational 8-week cohort metric</strong>—not causal proof of long-term retention or habit formation.
            In fact, RCT treatment vs. control frequency converged to parity by Week 16 (−0.03%).
        </div>
        """,
        unsafe_allow_html=True,
    )

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Active Night Customers", f"{cust['active_night_customers']:,}", "21.35% of 42,000 customer base", PALETTE["blue"])
    with k2:
        render_kpi_card("Night Repeat Rate", f"{cust['night_repeat_rate_pct']:.2f}%", f"{cust['repeat_night_customers']:,} placed 2+ night orders", PALETTE["teal"])
    with k3:
        nvr = cust["new_vs_repeat_orders"]
        aov_new = float(nvr.loc[nvr["order_stage"].str.startswith("1st"), "aov_gross"].iloc[0])
        aov_rep = float(nvr.loc[nvr["order_stage"].str.startswith("2nd"), "aov_gross"].iloc[0])
        render_kpi_card("1st vs Repeat Night AOV", f"₹{aov_new:.2f} | ₹{aov_rep:.2f}", "Baskets stay stable across repeat orders")
    with k4:
        segs = cust["segments"].set_index("customer_segment")
        both_cnt = int(segs.loc["Both Day & Night", "customers"])
        night_only = int(segs.loc["Night Only", "customers"])
        render_kpi_card("Cross-Window Footprint", f"{both_cnt:,} Dual | {night_only:,} Night-Only", "86.3% of night shoppers also order by day", PALETTE["green"])

    c1, c2 = st.columns([1.15, 1.0])
    with c1:
        st.plotly_chart(chart_customer_frequency(cust["frequency_distribution"]), width="stretch")
    with c2:
        pre_df = cust["pre_launch_adoption"]
        fig = px.bar(
            pre_df,
            x="pre_launch_tier",
            y="night_adoption_pct",
            text=pre_df["night_adoption_pct"].map(lambda v: f"{v:.1f}%"),
        )
        fig.update_traces(
            textposition="outside",
            textfont=dict(color=PALETTE["ink"], size=11),
            marker=dict(
                color=[PALETTE["subtle"], PALETTE["blue"], PALETTE["teal"], PALETTE["lime"]],
                line=dict(color=PALETTE["ink"], width=1.2),
            ),
        )
        fig.update_xaxes(title_text="Pre-Launch Activity Tier (Weeks 1–8)")
        fig.update_yaxes(title_text="Night Adoption Rate (%)", range=[0, float(pre_df["night_adoption_pct"].max()) * 1.24])
        st.plotly_chart(style_plotly_fig(fig, "Night Adoption by Pre-Launch Engagement Tier", height=370), width="stretch")

    t1, t2, t3 = st.tabs(["Customer Footprint Segments", "1st vs. Repeat Night Orders", "Repeat Behaviour by City & RCT Arm"])
    with t1:
        st.dataframe(cust["segments"], width="stretch", hide_index=True)
    with t2:
        st.dataframe(cust["new_vs_repeat_orders"], width="stretch", hide_index=True)
    with t3:
        st.dataframe(cust["repeat_by_city_and_arm"], width="stretch", hide_index=True)


def render_operations_intelligence() -> None:
    """Section F: Operations Intelligence."""
    render_section_header(
        "Section F • Fulfillment & Store-Level Diagnostics",
        "Operations Intelligence",
        "Hourly cost-to-serve curves, the 15-minute vs. 10-minute SLA paradox, refund independence from lateness, and store-level capacity.",
    )
    render_operations_illustration()

    ops = get_operations_intelligence()
    hourly = ops["hourly_profile"]
    sla = ops["sla_diagnostics"].set_index("day_part")

    night_h = hourly[hourly["day_part"] == "Night"]
    peak_0_1 = int(night_h[night_h["hour"].isin([0, 1])]["orders"].sum())
    tail_3 = int(night_h[night_h["hour"] == 3]["orders"].sum())
    tot_n = int(night_h["orders"].sum())

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("00:00–01:59 Concentration", f"{100.0 * peak_0_1 / tot_n:.1f}%", f"{peak_0_1:,} of {tot_n:,} night orders", PALETTE["teal"])
    with k2:
        render_kpi_card("03:00–03:59 Tail Hour", f"{100.0 * tail_3 / tot_n:.1f}% ({tail_3:,})", "Highest refund rate: 3.26% GMV", PALETTE["amber"])
    with k3:
        render_kpi_card(
            "Night vs Day Actual Speed",
            f"{sla.loc['Night', 'mean_delivered_min']:.2f} vs {sla.loc['Day', 'mean_delivered_min']:.2f} min",
            f"Night <=10 min: {sla.loc['Night', 'within_10_min_pct']:.2f}% (vs 15m SLA)",
            PALETTE["blue"],
        )
    with k4:
        render_kpi_card("Night Rider Surcharge", "₹58.00 / order", "+₹24.00 (+70.6%) over core ₹34 day rate", PALETTE["red"])

    st.plotly_chart(chart_hourly_cost_and_volume(hourly), width="stretch")

    tab_sla, tab_stores, tab_dow = st.tabs(
        ["SLA Paradox & Refund Drivers", "All 16 Night-Enabled Stores", "Day-of-Week & Cancellation Rates"]
    )
    with tab_sla:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("##### Promised SLA vs. Actual Delivery Time")
            st.dataframe(ops["sla_diagnostics"], width="stretch", hide_index=True)
            st.caption(
                "Night on-time rate (80.31%) beats Day (66.58%) purely because night SLA is relaxed from 10 to 15 minutes."
            )
        with c2:
            st.markdown("##### Refund Rate by Delivery Timeliness")
            st.dataframe(ops["refund_vs_timeliness"], width="stretch", hide_index=True)
            st.caption(
                "Night on-time orders have a 4.68% refund incidence vs 4.40% for late orders—proving night refunds stem from picking/inventory/freshness issues rather than delivery speed."
            )
    with tab_stores:
        st.markdown("##### 16 Night-Enabled Dark Stores (56 Nights Each — Zero-Order Store-Nights Included)")
        st.dataframe(
            ops["store_performance"].style.format(
                {
                    "total_night_orders": "{:,}",
                    "avg_orders_per_night": "{:.2f}",
                    "fixed_store_cost_inr": "₹{:,.0f}",
                    "total_cm_primary": "₹{:+,.0f}",
                    "cm_per_order_primary": "₹{:+,.2f}",
                    "cm_per_order_1p": "₹{:+,.2f}",
                }
            ),
            width="stretch",
            hide_index=True,
        )
    with tab_dow:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("##### Day-of-Week Consistency (No Weekend Surge)")
            st.dataframe(ops["dow_profile"][ops["dow_profile"]["day_part"] == "Night"], width="stretch", hide_index=True)
        with c2:
            st.markdown("##### Post-Launch Order Cancellation Rates")
            st.dataframe(ops["cancellation_rates"], width="stretch", hide_index=True)

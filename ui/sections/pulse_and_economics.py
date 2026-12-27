"""Sections A (Pulse Overview) and B (Economics Explorer)."""

from __future__ import annotations

import streamlit as st

from nightpulse.config import CANONICAL_CITIES
from nightpulse.financials import (
    get_city_financials,
    get_pnl_decomposition,
    get_pulse_summary,
    get_sensitivity_comparison,
    get_weekly_financial_trend,
)
from ui.charts import chart_cm_waterfall, chart_weekly_orders_and_margin
from ui.illustrations import (
    render_economics_illustration,
    render_pulse_illustration,
    render_refund_doublecount_diagram,
    render_timeline_ribbon,
)
from ui.theme import PALETTE, render_kpi_card, render_section_header


def render_pulse_overview() -> None:
    """Section A: Pulse Overview."""
    render_section_header(
        "Section A • Executive Pulse",
        "Pulse Overview",
        "Is Zippto's midnight-to-4 AM service commercially viable—and did free delivery build profitable habit?",
    )
    render_pulse_illustration()

    pulse = get_pulse_summary()

    st.markdown(
        f"""
        <div class="np-callout">
            <strong>Core Verified Verdict:</strong> Late-night delivery generates genuine incremental demand
            (<strong>{pulse['night_order_share_pct']:.2f}%</strong> of post-launch volume; <strong>+{pulse['experiment_lift_pct']:.2f}%</strong>
            RCT lift with zero day cannibalization), <strong>but loses money overall</strong>
            (<strong>−₹{abs(pulse['night_cm_per_order_primary']):.2f}/order</strong> primary;
            <strong>−₹{abs(pulse['night_cm_per_order_1p']):.2f}/order</strong> under 1P unrecovered-refund sensitivity).
            Both blanket shutdown (CFO) and permanent free delivery (Growth) are suboptimal:
            <strong>Bengaluru breaks even at a ₹25 delivery fee</strong>, whereas blanket ₹0 delivery cut variable contribution per user by
            <strong>−33.1%</strong> and its volume lift vanished to <strong>−0.03% by Week 16</strong>.
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card(
            "Cleaned Delivered Orders (16w)",
            f"{pulse['cleaned_delivered_orders_16w']:,}",
            f"{pulse['post_launch_orders']:,} since 28 Sep launch",
            PALETTE["blue"],
        )
    with c2:
        render_kpi_card(
            "Night Order Share (Post-Launch)",
            f"{pulse['night_order_share_pct']:.2f}%",
            f"{pulse['night_orders']:,} Night vs {pulse['day_orders']:,} Day",
            PALETTE["teal"],
        )
    with c3:
        render_kpi_card(
            "Night vs Day CM / Order",
            f"−₹{abs(pulse['night_cm_per_order_primary']):.2f} | +₹{pulse['day_cm_per_order_primary']:.2f}",
            f"1P sensitivity: −₹{abs(pulse['night_cm_per_order_1p']):.2f} Night",
            PALETTE["red"],
        )
    with c4:
        render_kpi_card(
            "RCT Free-Delivery Lift",
            f"+{pulse['experiment_lift_pct']:.2f}%",
            f"{pulse['experiment_treatment_orders_per_user']:.4f} vs {pulse['experiment_control_orders_per_user']:.4f} orders/user",
            PALETTE["amber"],
        )

    st.markdown("<div style='height: 0.7rem;'></div>", unsafe_allow_html=True)

    c5, c6, c7, c8 = st.columns(4)
    with c5:
        render_kpi_card(
            "Night vs Day AOV (Gross GMV)",
            f"₹{pulse['night_aov_gross']:.2f} | ₹{pulse['day_aov_gross']:.2f}",
            "Night basket is ₹100.22 smaller (−17.4%)",
        )
    with c6:
        render_kpi_card(
            "On-Time Delivery %",
            f"{pulse['night_on_time_pct']:.2f}% | {pulse['day_on_time_pct']:.2f}%",
            "Night SLA is 15 min vs Day 10 min SLA",
            PALETTE["teal"],
        )
    with c7:
        render_kpi_card(
            "Refund Rate (GMV %)",
            f"{pulse['night_refund_rate_pct']:.2f}% | {pulse['day_refund_rate_pct']:.2f}%",
            "Night refund rate is 50% higher than Day",
            PALETTE["red"],
        )
    with c8:
        render_kpi_card(
            "Night Repeat Rate (8w)",
            f"{pulse['night_repeat_rate_pct']:.2f}%",
            f"{pulse['repeat_night_customers']:,} / {pulse['active_night_customers']:,} night shoppers (descriptive)",
            PALETTE["green"],
        )

    st.markdown("<div style='height: 0.6rem;'></div>", unsafe_allow_html=True)

    render_timeline_ribbon()
    weekly = get_weekly_financial_trend()
    st.plotly_chart(chart_weekly_orders_and_margin(weekly), width="stretch")

    st.markdown("#### City Night Economics Snapshot")
    city_df = get_city_financials()
    disp = city_df[
        ["city", "night_orders", "orders_per_store_night", "night_net_gmv", "night_cm_per_order_primary", "night_cm_per_order_1p", "breakeven_orders_at_25_fee"]
    ].copy()
    disp.columns = ["City", "Night Orders", "Orders / Store-Night", "Night Net GMV (₹)", "CM/Ord Primary (₹)", "CM/Ord 1P (₹)", "Break-Even (@ ₹25 Fee)"]
    st.dataframe(
        disp.style.format(
            {
                "Night Orders": "{:,}",
                "Orders / Store-Night": "{:.1f}",
                "Night Net GMV (₹)": "₹{:,.0f}",
                "CM/Ord Primary (₹)": "₹{:+,.2f}",
                "CM/Ord 1P (₹)": "₹{:+,.2f}",
                "Break-Even (@ ₹25 Fee)": "{:.1f}",
            }
        ),
        width="stretch",
        hide_index=True,
    )
    st.caption(
        "Note: Every night-enabled store incurs ₹2,300/night (₹515,200/city across 224 store-nights). "
        "Break-even at ₹25 delivery fee requires ~39 orders/store-night; Bengaluru already achieves 44.9 orders/store-night."
    )


def render_economics_explorer() -> None:
    """Section B: Economics Explorer."""
    render_section_header(
        "Section B • Financial Investigation",
        "Economics Explorer",
        "Traceable unit economics, fixed store-night allocation, and refund accounting sensitivities across cities and day-parts.",
    )
    render_economics_illustration()

    f1, f2, f3, f4 = st.columns(4)
    with f1:
        city_opt = st.selectbox("City Scope", ["All Cities", *CANONICAL_CITIES], key="econ_city")
    with f2:
        part_opt = st.selectbox("Window", ["Night", "Day"], key="econ_part")
    with f3:
        basis_map = {
            "Primary: 22% Net-GMV Commission": "primary",
            "Sensitivity: 1P Full-Refund (−100%)": "1p_full_refund",
            "Sensitivity: Ex-Refund Delivered": "ex_refund",
        }
        basis_label = st.selectbox("Refund Accounting Basis", list(basis_map.keys()), key="econ_basis")
        basis = basis_map[basis_label]
    with f4:
        scale_opt = st.radio("Waterfall Scale", ["Per Order (₹)", "Total 8-Week (₹)"], horizontal=True, key="econ_scale")

    pnl = get_pnl_decomposition(city=city_opt, day_part=part_opt, basis=basis)  # type: ignore[arg-type]

    m1, m2, m3, m4, m5 = st.columns(5)
    with m1:
        render_kpi_card("Delivered Orders", f"{pnl['orders']:,}", f"{pnl['store_nights']} store-nights ({pnl['zero_order_store_nights']} zero-order)")
    with m2:
        render_kpi_card("Net GMV", f"₹{pnl['net_gmv']:,.0f}", f"Gross ₹{pnl['gross_gmv']:,.0f} − Refunds ₹{pnl['refunds']:,.0f}")
    with m3:
        render_kpi_card("Net Revenue", f"₹{pnl['net_revenue_after_refund']:,.0f}", f"Discounts ₹{pnl['discounts']:,.0f} | Fees ₹{pnl['delivery_fees']:,.0f}", PALETTE["blue"])
    with m4:
        render_kpi_card("Operating + Store Cost", f"₹{pnl['rider_cost'] + pnl['packaging_cost'] + pnl['fixed_store_cost']:,.0f}", f"Rider ₹{pnl['rider_cost']:,.0f} | Store ₹{pnl['fixed_store_cost']:,.0f}", PALETTE["amber"])
    with m5:
        cm_color = PALETTE["green"] if pnl["cm_per_order"] >= 0 else PALETTE["red"]
        render_kpi_card("CM / Order (Total CM)", f"₹{pnl['cm_per_order']:+,.2f}", f"Total: ₹{pnl['total_cm']:+,.0f}", cm_color)

    st.plotly_chart(
        chart_cm_waterfall(
            pnl["waterfall"],
            per_order=(scale_opt == "Per Order (₹)"),
            title=f"{city_opt} — {part_opt} Contribution Margin Waterfall ({basis_label})",
        ),
        width="stretch",
    )

    tab_sens, tab_city, tab_sql = st.tabs(
        ["Refund Accounting Sensitivity", "City-Level Night & Day P&L", "SQL & Source Traceability"]
    )
    with tab_sens:
        render_refund_doublecount_diagram()
        st.markdown(
            "Avoids double-counting refunds: **Primary** applies `22%` margin to `(GMV − Refund − Discount)`, "
            "while **1P Full-Refund** deducts `100%` of unrecovered refund value (`0.22` margin + `0.78` COGS) from ex-refund revenue."
        )
        st.dataframe(
            get_sensitivity_comparison().style.format(
                {
                    "Orders": "{:,}",
                    "Primary CM/Order (22% Net GMV)": "₹{:+,.2f}",
                    "1P Full-Refund CM/Order (−100%)": "₹{:+,.2f}",
                    "Ex-Refund CM/Order (0%)": "₹{:+,.2f}",
                    "Primary Total CM (₹)": "₹{:+,.2f}",
                    "1P Full-Refund Total CM (₹)": "₹{:+,.2f}",
                }
            ),
            width="stretch",
            hide_index=True,
        )
    with tab_city:
        cf = get_city_financials()
        st.dataframe(
            cf[
                [
                    "city", "night_orders", "orders_per_store_night", "night_net_gmv",
                    "night_discounts", "night_delivery_fees", "night_rider_cost",
                    "night_packaging_cost", "fixed_store_cost", "night_total_cm_primary",
                    "night_cm_per_order_primary", "day_cm_per_order_primary", "breakeven_orders_at_25_fee",
                ]
            ].style.format(
                {
                    "night_orders": "{:,}",
                    "orders_per_store_night": "{:.2f}",
                    "night_net_gmv": "₹{:,.0f}",
                    "night_discounts": "₹{:,.0f}",
                    "night_delivery_fees": "₹{:,.0f}",
                    "night_rider_cost": "₹{:,.0f}",
                    "night_packaging_cost": "₹{:,.0f}",
                    "fixed_store_cost": "₹{:,.0f}",
                    "night_total_cm_primary": "₹{:+,.0f}",
                    "night_cm_per_order_primary": "₹{:+,.2f}",
                    "day_cm_per_order_primary": "₹{:+,.2f}",
                    "breakeven_orders_at_25_fee": "{:.1f}",
                }
            ),
            width="stretch",
            hide_index=True,
        )
    with tab_sql:
        st.markdown("**Source Tables:** `clean_delivered_orders` (joined to `clean_refunds`, `cost_rider_by_hour`, `cost_parameters`) + `store_night_grid` (`stores(night_enabled=TRUE) CROSS JOIN post_launch_dates`).")
        st.code(
            """-- Exact DuckDB SQL backing Economics Explorer (Primary Net-GMV Basis)
WITH store_fixed AS (
    SELECT SUM(store_night_cost_inr) AS fixed_store_cost
    FROM store_night_grid
    -- Optional city filter applied consistently to both orders and store_night_grid
)
SELECT
    COUNT(*) AS orders,
    SUM(gmv) AS gross_gmv,
    SUM(refund_abs) AS refunds,
    SUM(net_gmv) AS net_gmv,
    SUM(discount) AS discounts,
    SUM(delivery_fee) AS delivery_fees,
    SUM(net_revenue_primary) AS net_revenue,
    SUM(rider_cost_per_order) AS rider_cost,
    SUM(packaging_cost) AS packaging_cost,
    (SUM(cm_var_primary) - COALESCE(sf.fixed_store_cost, 0.0)) / COUNT(*) AS cm_per_order
FROM clean_delivered_orders
CROSS JOIN store_fixed sf
WHERE since_launch = TRUE AND day_part = 'Night';""",
            language="sql",
        )

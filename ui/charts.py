"""Reusable Plotly charts for NightPulse."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from .theme import PALETTE, style_plotly_fig


def chart_weekly_orders_and_margin(weekly_df: pd.DataFrame) -> go.Figure:
    """Plot 16-week Day vs Night delivered orders and highlight Week 9 launch."""
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    for part, color in [("Day", PALETTE["blue"]), ("Night", PALETTE["teal"])]:
        sub = weekly_df[weekly_df["day_part"] == part]
        fig.add_trace(
            go.Bar(
                x=sub["week_num"],
                y=sub["orders"],
                name=f"{part} Orders",
                marker_color=color,
                opacity=0.88 if part == "Night" else 0.65,
            ),
            secondary_y=False,
        )
    night_sub = weekly_df[weekly_df["day_part"] == "Night"]
    fig.add_trace(
        go.Scatter(
            x=night_sub["week_num"],
            y=night_sub["cm_per_order_primary"],
            name="Night CM / Order (₹)",
            mode="lines+markers",
            line=dict(color=PALETTE["red"], width=2.5),
            marker=dict(size=7),
        ),
        secondary_y=True,
    )
    fig.add_vline(x=8.5, line_dash="dash", line_color=PALETTE["amber"], annotation_text="Night Launch (W9)", annotation_position="top left")
    fig.update_layout(barmode="stack")
    fig.update_xaxes(title_text="Week Number (W1 = 3 Aug 2026, W9 = 28 Sep Launch)", dtick=1)
    fig.update_yaxes(title_text="Delivered Orders", secondary_y=False)
    fig.update_yaxes(title_text="Night CM / Order (₹)", secondary_y=True, gridcolor="rgba(0,0,0,0)")
    return style_plotly_fig(fig, "16-Week Orders & Night CM Trajectory", height=390)


def chart_cm_waterfall(waterfall_df: pd.DataFrame, per_order: bool = True, title: str = "") -> go.Figure:
    """Plot contribution margin decomposition waterfall (per-order or total INR)."""
    col = "per_order_inr" if per_order else "total_inr"
    measures = ["relative" if k != "total" else "total" for k in waterfall_df["kind"]]
    vals = waterfall_df[col].tolist()
    labels = waterfall_df["component"].tolist()
    text_vals = [f"₹{v:+,.2f}" if per_order else f"₹{v:+,.0f}" for v in vals]

    fig = go.Figure(
        go.Waterfall(
            orientation="v",
            measure=measures,
            x=labels,
            y=vals,
            text=text_vals,
            textposition="outside",
            connector=dict(line=dict(color=PALETTE["border"], width=1)),
            increasing=dict(marker=dict(color=PALETTE["green"])),
            decreasing=dict(marker=dict(color=PALETTE["red"])),
            totals=dict(marker=dict(color=PALETTE["amber"] if vals[-1] < 0 else PALETTE["teal"])),
        )
    )
    fig.update_yaxes(title_text="₹ per Order" if per_order else "Total ₹ (8 Weeks)")
    fig.update_xaxes(tickangle=-22)
    return style_plotly_fig(fig, title or "Contribution Margin Waterfall", height=430)


def chart_experiment_lift_and_decay(weekly_df: pd.DataFrame) -> go.Figure:
    """Plot Week 9-16 relative lift % with 95% confidence interval ribbon."""
    fig = go.Figure()
    x = weekly_df["launch_week"]
    y = weekly_df["relative_lift_pct"]
    low = weekly_df["ci_rel_low_pct"]
    high = weekly_df["ci_rel_high_pct"]

    fig.add_trace(
        go.Scatter(
            x=list(x) + list(x[::-1]),
            y=list(high) + list(low[::-1]),
            fill="toself",
            fillcolor="rgba(167, 139, 250, 0.18)",
            line=dict(color="rgba(0,0,0,0)"),
            name="95% Confidence Band",
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            mode="lines+markers+text",
            text=[f"{v:+.1f}%" for v in y],
            textposition="top center",
            line=dict(color=PALETTE["blue"], width=3),
            marker=dict(size=8, color=[PALETTE["green"] if p < 0.05 else PALETTE["amber"] for p in weekly_df["p_holm"]]),
            name="Weekly Lift % (Green: Holm p < 0.05)",
        )
    )
    fig.add_hline(y=0, line_dash="dash", line_color=PALETTE["red"], annotation_text="Zero Causal Effect", annotation_position="bottom left")
    fig.update_xaxes(title_text="Weeks Since Launch (Week 1 = 28 Sep, Week 8 = 16 Nov)", dtick=1)
    fig.update_yaxes(title_text="Free-Delivery Lift (%)")
    return style_plotly_fig(fig, "Weekly RCT Novelty Decay (+36.6% to −0.03% by Week 8)", height=400)


def chart_experiment_city_forest(city_df: pd.DataFrame) -> go.Figure:
    """Plot city-level RCT relative lift forest plot with 95% confidence intervals."""
    df = city_df.sort_values("relative_lift_pct", ascending=True)
    fig = go.Figure(
        go.Scatter(
            x=df["relative_lift_pct"],
            y=df["City"],
            mode="markers",
            marker=dict(
                size=11,
                color=[PALETTE["teal"] if p < 0.05 else PALETTE["amber"] for p in df["p_holm"]],
            ),
            error_x=dict(
                type="data",
                symmetric=False,
                array=(df["ci_rel_high_pct"] - df["relative_lift_pct"]).tolist(),
                arrayminus=(df["relative_lift_pct"] - df["ci_rel_low_pct"]).tolist(),
                color=PALETTE["blue"],
                thickness=2,
            ),
            customdata=df[["p_value", "p_holm", "mean_control", "mean_treatment"]],
            hovertemplate=(
                "<b>%{y}</b><br>Lift: %{x:+.2f}%<br>"
                "Control: %{customdata[2]:.4f} | Treatment: %{customdata[3]:.4f}<br>"
                "Raw p: %{customdata[0]:.4g} | Holm p: %{customdata[1]:.4g}<extra></extra>"
            ),
            name="City Lift ± 95% CI",
        )
    )
    fig.add_vline(x=0, line_dash="dash", line_color=PALETTE["red"])
    fig.update_xaxes(title_text="Relative Lift in Night Orders / User (%)")
    return style_plotly_fig(fig, "City-Level Experiment Lift (Teal: Holm p < 0.05; Amber: Borderline)", height=340)


def chart_city_opportunity_matrix(city_df: pd.DataFrame) -> go.Figure:
    """Plot 4-city quadrant scatter: store-night density vs Night CM/order."""
    fig = go.Figure()
    pos_map = {
        "Bengaluru": "bottom center",
        "Mumbai": "top center",
        "Gurugram": "top right",
        "Hyderabad": "bottom left",
    }
    text_positions = [pos_map.get(c, "top center") for c in city_df["city"]]
    colors = [PALETTE["green"] if v > -10 else PALETTE["amber"] if v > -25 else PALETTE["red"] for v in city_df["night_cm_per_order_primary"]]
    fig.add_trace(
        go.Scatter(
            x=city_df["orders_per_store_night"],
            y=city_df["night_cm_per_order_primary"],
            mode="markers+text",
            text=city_df["city"],
            textposition=text_positions,
            marker=dict(
                size=(city_df["night_net_gmv"] / 140_000).clip(lower=18, upper=46),
                color=colors,
                line=dict(width=1.5, color=PALETTE["ink"]),
            ),
            customdata=city_df[["breakeven_orders_at_25_fee", "night_refund_rate_pct", "opportunity_index"]],
            hovertemplate=(
                "<b>%{text}</b><br>Density: %{x:.1f} orders/store-night<br>"
                "Night CM/order: ₹%{y:.2f}<br>"
                "Break-even (@ ₹25 fee): %{customdata[0]:.1f}/night<br>"
                "Refund rate: %{customdata[1]:.2f}% | Index: %{customdata[2]:.1f}<extra></extra>"
            ),
            name="Cities (Bubble = Night Net GMV)",
        )
    )
    fig.add_hline(y=0, line_dash="dash", line_color=PALETTE["green"], annotation_text="Break-Even CM = ₹0", annotation_position="top left")
    fig.add_vline(x=39.1, line_dash="dot", line_color=PALETTE["blue"], annotation_text="39.1/night BE (@ ₹25 fee)", annotation_position="bottom left")
    fig.update_xaxes(title_text="Night Orders per Store-Night", range=[14, 51])
    fig.update_yaxes(title_text="Night CM / Order (₹, Primary)", range=[-68, 18])
    return style_plotly_fig(fig, "City Opportunity Matrix: Density vs. Margin", height=420)


def chart_hourly_cost_and_volume(hourly_df: pd.DataFrame) -> go.Figure:
    """Plot 24-hour order volume vs hourly rider cost and variable CM."""
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    bar_colors = [PALETTE["teal"] if dp == "Night" else PALETTE["blue"] for dp in hourly_df["day_part"]]
    fig.add_trace(
        go.Bar(
            x=hourly_df["hour"],
            y=hourly_df["orders"],
            name="Orders (Teal = Night 00–03)",
            marker_color=bar_colors,
            opacity=0.85,
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=hourly_df["hour"],
            y=hourly_df["rider_cost_per_order"],
            name="Rider Cost / Order (₹)",
            mode="lines+markers",
            line=dict(color=PALETTE["amber"], width=2.5),
        ),
        secondary_y=True,
    )
    fig.add_trace(
        go.Scatter(
            x=hourly_df["hour"],
            y=hourly_df["var_cm_per_order_primary"],
            name="Variable CM / Order (₹, pre-store fixed)",
            mode="lines+markers",
            line=dict(color=PALETTE["green"], width=2, dash="dot"),
        ),
        secondary_y=True,
    )
    fig.update_xaxes(title_text="Hour of Day (IST)", dtick=1)
    fig.update_yaxes(title_text="Post-Launch Orders", secondary_y=False)
    fig.update_yaxes(title_text="INR per Order (₹)", secondary_y=True, gridcolor="rgba(0,0,0,0)")
    return style_plotly_fig(fig, "Hourly Order Concentration vs. Rider Surcharge & Variable Margin (IST)", height=400)


def chart_customer_frequency(freq_df: pd.DataFrame) -> go.Figure:
    """Plot customer night order frequency histogram."""
    fig = go.Figure(
        go.Bar(
            x=freq_df["order_count_bucket"],
            y=freq_df["customers"],
            text=freq_df["pct_of_night_customers"].map(lambda v: f"{v:.1f}%"),
            textposition="outside",
            marker_color=[PALETTE["amber"] if b == 1 else PALETTE["teal"] for b in freq_df["order_count_bucket"]],
            name="Night Customers",
        )
    )
    fig.update_xaxes(title_text="Night Orders Placed Since Launch (8 Weeks)", dtick=1)
    fig.update_yaxes(title_text="Unique Active Night Customers")
    return style_plotly_fig(fig, "Night Order Frequency (85.72% Repeat)", height=360)


def chart_scenario_comparison(scenarios_df: pd.DataFrame) -> go.Figure:
    """Plot Baseline vs Upside vs Downside total Night Contribution Margin."""
    colors = [
        PALETTE["green"] if v > 0 else (PALETTE["amber"] if v > -800_000 else PALETTE["red"])
        for v in scenarios_df["Total Night CM (₹)"]
    ]
    fig = go.Figure(
        go.Bar(
            x=scenarios_df["Scenario"],
            y=scenarios_df["Total Night CM (₹)"],
            text=[f"₹{v:+,.0f}<br>(₹{cm:+.2f}/ord)" for v, cm in zip(scenarios_df["Total Night CM (₹)"], scenarios_df["Net CM / Order (₹)"])],
            textposition="outside",
            marker_color=colors,
        )
    )
    fig.add_hline(y=0, line_dash="dash", line_color=PALETTE["ink"])
    fig.update_yaxes(title_text="8-Week Night CM (₹)")
    return style_plotly_fig(fig, "NightShift Scenarios (Sensitivity — Not a Forecast)", height=390)

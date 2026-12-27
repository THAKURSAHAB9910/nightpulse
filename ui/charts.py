"""Reusable highlighted Plotly charts & visual diagrams for NightPulse."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from .theme import PALETTE, style_plotly_fig


def _callout_style(border_color: str) -> dict:
    return dict(
        bgcolor="rgba(21, 15, 38, 0.90)",
        bordercolor=border_color,
        borderwidth=1.2,
        borderpad=4,
        font=dict(size=11, color=PALETTE["ink"], family="JetBrains Mono, monospace"),
    )


def chart_weekly_orders_and_margin(weekly_df: pd.DataFrame) -> go.Figure:
    """Plot 16-week Day vs Night delivered orders and highlight Week 9 launch."""
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_vrect(
        x0=8.5,
        x1=16.5,
        fillcolor="rgba(45, 212, 191, 0.08)",
        line_width=0,
        layer="below",
    )
    for part, color in [("Day", PALETTE["blue"]), ("Night", PALETTE["teal"])]:
        sub = weekly_df[weekly_df["day_part"] == part]
        fig.add_trace(
            go.Bar(
                x=sub["week_num"],
                y=sub["orders"],
                name=f"{part} Orders",
                marker=dict(
                    color=color,
                    line=dict(color=PALETTE["ink"] if part == "Night" else "rgba(167,139,250,0.45)", width=1.0),
                ),
                opacity=0.92 if part == "Night" else 0.72,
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
            line=dict(color=PALETTE["orange"], width=3),
            marker=dict(size=8, color=PALETTE["orange"], line=dict(color=PALETTE["ink"], width=1.4)),
        ),
        secondary_y=True,
    )
    fig.add_vline(
        x=8.5,
        line_dash="dash",
        line_color=PALETTE["lime"],
        line_width=2,
        annotation_text="Night Launch (W9)",
        annotation_position="top left",
        annotation_font=dict(color=PALETTE["lime"], size=11),
        annotation_bgcolor="rgba(21, 15, 38, 0.88)",
        annotation_bordercolor=PALETTE["lime"],
        annotation_borderwidth=1,
    )
    fig.update_layout(barmode="stack")
    fig.update_xaxes(title_text="Week (W1 = 3 Aug, W9 = 28 Sep Launch)", dtick=1, range=[0.4, 16.6])
    fig.update_yaxes(title_text="Delivered Orders", secondary_y=False)
    fig.update_yaxes(title_text="Night CM (₹)", secondary_y=True, gridcolor="rgba(0,0,0,0)")
    return style_plotly_fig(fig, "16-Week Orders & Night CM Trajectory", height=420)


def chart_cm_waterfall(waterfall_df: pd.DataFrame, per_order: bool = True, title: str = "") -> go.Figure:
    """Plot contribution margin decomposition waterfall with highlighted zero threshold."""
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
            textfont=dict(color=PALETTE["ink"], size=11),
            connector=dict(line=dict(color=PALETTE["blue"], width=1.4, dash="dot")),
            increasing=dict(marker=dict(color=PALETTE["green"], line=dict(color=PALETTE["ink"], width=1.2))),
            decreasing=dict(marker=dict(color=PALETTE["red"], line=dict(color=PALETTE["ink"], width=1.2))),
            totals=dict(marker=dict(color=PALETTE["orange"] if vals[-1] < 0 else PALETTE["teal"], line=dict(color=PALETTE["ink"], width=1.5))),
        )
    )
    fig.add_hline(y=0, line_dash="dash", line_color=PALETTE["lime"], line_width=1.4)
    fig.update_yaxes(title_text="₹ per Order" if per_order else "Total ₹ (8 Weeks)")
    fig.update_xaxes(tickangle=-22)
    return style_plotly_fig(fig, title or "Contribution Margin Waterfall", height=440)


def chart_experiment_lift_and_decay(weekly_df: pd.DataFrame) -> go.Figure:
    """Plot Week 9-16 relative lift % with highlighted confidence band & decay callouts."""
    fig = go.Figure()
    x = weekly_df["launch_week"]
    y = weekly_df["relative_lift_pct"]
    low = weekly_df["ci_rel_low_pct"]
    high = weekly_df["ci_rel_high_pct"]

    fig.add_hrect(y0=0, y1=float(high.max()) + 4, fillcolor="rgba(45, 212, 191, 0.06)", line_width=0, layer="below")
    fig.add_trace(
        go.Scatter(
            x=list(x) + list(x[::-1]),
            y=list(high) + list(low[::-1]),
            fill="toself",
            fillcolor="rgba(167, 139, 250, 0.25)",
            line=dict(color="rgba(167, 139, 250, 0.45)", width=1),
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
            textfont=dict(color=PALETTE["ink"], size=11),
            line=dict(color=PALETTE["teal"], width=3.2),
            marker=dict(
                size=10,
                color=[PALETTE["lime"] if p < 0.05 else PALETTE["orange"] for p in weekly_df["p_holm"]],
                line=dict(color=PALETTE["ink"], width=1.6),
            ),
            name="Weekly Lift % (Lime: Holm p < 0.05)",
        )
    )
    fig.add_hline(
        y=0,
        line_dash="dash",
        line_color=PALETTE["red"],
        line_width=1.8,
        annotation_text="Zero Causal Effect",
        annotation_position="bottom left",
        annotation_font=dict(color=PALETTE["red"], size=11),
    )
    if len(weekly_df) >= 8:
        fig.add_annotation(
            x=float(x.iloc[0]),
            y=float(y.iloc[0]),
            ax=95,
            ay=-24,
            text=f"Launch Spike: +{y.iloc[0]:.1f}%",
            showarrow=True,
            arrowhead=2,
            arrowcolor=PALETTE["lime"],
            **_callout_style(PALETTE["lime"]),
        )
        fig.add_annotation(
            x=float(x.iloc[-1]),
            y=float(y.iloc[-1]),
            ax=-68,
            ay=36,
            text=f"W8 Fade: {y.iloc[-1]:+.2f}% (NS)",
            showarrow=True,
            arrowhead=2,
            arrowcolor=PALETTE["orange"],
            **_callout_style(PALETTE["orange"]),
        )
    fig.update_xaxes(title_text="Weeks Since Launch (Week 1 = 28 Sep, Week 8 = 16 Nov)", dtick=1)
    fig.update_yaxes(
        title_text="Free-Delivery Lift (%)",
        range=[min(float(low.min()) - 6.0, -15.0), float(high.max()) + 14.0],
    )
    return style_plotly_fig(fig, "Weekly RCT Novelty Decay (+36.6% to −0.03% by W8)", height=435)


def chart_experiment_city_forest(city_df: pd.DataFrame) -> go.Figure:
    """Plot city-level RCT relative lift forest plot with shaded positive zone and 95% CIs."""
    df = city_df.sort_values("relative_lift_pct", ascending=True)
    fig = go.Figure()
    fig.add_vrect(x0=0, x1=35, fillcolor="rgba(45, 212, 191, 0.07)", line_width=0, layer="below")
    fig.add_trace(
        go.Scatter(
            x=df["relative_lift_pct"],
            y=df["City"],
            mode="markers+text",
            text=[f"{v:+.1f}%" for v in df["relative_lift_pct"]],
            textposition="top center",
            textfont=dict(color=PALETTE["ink"], size=11),
            marker=dict(
                size=12,
                color=[PALETTE["teal"] if p < 0.05 else PALETTE["amber"] for p in df["p_holm"]],
                line=dict(color=PALETTE["ink"], width=1.6),
            ),
            error_x=dict(
                type="data",
                symmetric=False,
                array=(df["ci_rel_high_pct"] - df["relative_lift_pct"]).tolist(),
                arrayminus=(df["relative_lift_pct"] - df["ci_rel_low_pct"]).tolist(),
                color=PALETTE["blue"],
                thickness=2.4,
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
    fig.add_vline(x=0, line_dash="dash", line_color=PALETTE["red"], line_width=1.6)
    fig.update_xaxes(title_text="Relative Lift in Night Orders / User (%)")
    return style_plotly_fig(fig, "City-Level Experiment Lift (Teal: Holm p < 0.05; Amber: Borderline)", height=355)


def chart_city_opportunity_matrix(city_df: pd.DataFrame) -> go.Figure:
    """Plot 4-city quadrant scatter with highlighted scale vs consolidation zones."""
    fig = go.Figure()
    # Shaded quadrant backgrounds
    fig.add_shape(type="rect", x0=39.1, x1=51, y0=0, y1=18, fillcolor="rgba(52, 211, 153, 0.09)", line_width=0, layer="below")
    fig.add_shape(type="rect", x0=14, x1=39.1, y0=-68, y1=0, fillcolor="rgba(251, 113, 133, 0.08)", line_width=0, layer="below")

    pos_map = {
        "Bengaluru": "bottom center",
        "Mumbai": "top center",
        "Gurugram": "top right",
        "Hyderabad": "bottom right",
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
            textfont=dict(color=PALETTE["ink"], size=12),
            marker=dict(
                size=(city_df["night_net_gmv"] / 140_000).clip(lower=20, upper=48),
                color=colors,
                line=dict(width=2.2, color=PALETTE["ink"]),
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
    fig.add_hline(y=0, line_dash="dash", line_color=PALETTE["green"], line_width=1.8, annotation_text="Break-Even CM = ₹0", annotation_position="top left")
    fig.add_vline(x=39.1, line_dash="dot", line_color=PALETTE["blue"], line_width=1.8, annotation_text="39.1/nt BE (@ ₹25)", annotation_position="bottom left")
    fig.add_annotation(x=44.5, y=13.0, text="SCALE (@ ₹25)", showarrow=False, **_callout_style(PALETTE["green"]))
    fig.add_annotation(x=24.5, y=-18.0, text="CONSOLIDATE", showarrow=False, **_callout_style(PALETTE["red"]))
    fig.update_xaxes(title_text="Night Orders per Store-Night", range=[14, 52])
    fig.update_yaxes(title_text="Night CM / Order (₹, Primary)", range=[-68, 20])
    return style_plotly_fig(fig, "City Opportunity Matrix: Density vs. Margin", height=440)


def chart_hourly_cost_and_volume(hourly_df: pd.DataFrame) -> go.Figure:
    """Plot 24-hour order volume vs hourly rider cost with highlighted midnight window."""
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_vrect(
        x0=-0.5,
        x1=3.5,
        fillcolor="rgba(45, 212, 191, 0.12)",
        line_color="rgba(45, 212, 191, 0.45)",
        line_width=1,
        layer="below",
        annotation_text="Night 00–03 IST (₹58 Rider)",
        annotation_position="top left",
        annotation_font=dict(color=PALETTE["teal"], size=10.5),
    )
    bar_colors = [PALETTE["teal"] if dp == "Night" else PALETTE["blue"] for dp in hourly_df["day_part"]]
    fig.add_trace(
        go.Bar(
            x=hourly_df["hour"],
            y=hourly_df["orders"],
            name="Orders (Teal = Night 00–03)",
            marker=dict(color=bar_colors, line=dict(color=PALETTE["ink"], width=0.8)),
            opacity=0.88,
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=hourly_df["hour"],
            y=hourly_df["rider_cost_per_order"],
            name="Rider Cost / Order (₹)",
            mode="lines+markers",
            line=dict(color=PALETTE["amber"], width=3),
            marker=dict(size=7, line=dict(color=PALETTE["ink"], width=1)),
        ),
        secondary_y=True,
    )
    fig.add_trace(
        go.Scatter(
            x=hourly_df["hour"],
            y=hourly_df["var_cm_per_order_primary"],
            name="Variable CM / Order (₹, pre-store fixed)",
            mode="lines+markers",
            line=dict(color=PALETTE["green"], width=2.4, dash="dot"),
            marker=dict(size=7, line=dict(color=PALETTE["ink"], width=1)),
        ),
        secondary_y=True,
    )
    fig.update_xaxes(title_text="Hour of Day (IST)", dtick=1)
    fig.update_yaxes(title_text="Post-Launch Orders", secondary_y=False)
    fig.update_yaxes(title_text="INR per Order (₹)", secondary_y=True, gridcolor="rgba(0,0,0,0)")
    return style_plotly_fig(fig, "Hourly Order Concentration vs. Rider Surcharge & Variable Margin (IST)", height=410)


def chart_customer_frequency(freq_df: pd.DataFrame) -> go.Figure:
    """Plot customer night order frequency histogram with highlighted repeat cohort zone."""
    fig = go.Figure()
    fig.add_vrect(
        x0=1.5,
        x1=float(freq_df["order_count_bucket"].max()) + 0.5,
        fillcolor="rgba(45, 212, 191, 0.08)",
        line_width=0,
        layer="below",
        annotation_text="Repeat Cohort: 85.72% (2+ Orders)",
        annotation_position="top right",
        annotation_font=dict(color=PALETTE["lime"], size=11),
    )
    fig.add_trace(
        go.Bar(
            x=freq_df["order_count_bucket"],
            y=freq_df["customers"],
            text=freq_df["pct_of_night_customers"].map(lambda v: f"{v:.1f}%"),
            textposition="outside",
            textfont=dict(color=PALETTE["ink"], size=10.5),
            marker=dict(
                color=[PALETTE["amber"] if b == 1 else PALETTE["teal"] for b in freq_df["order_count_bucket"]],
                line=dict(color=PALETTE["ink"], width=1.1),
            ),
            name="Night Customers",
        )
    )
    fig.update_xaxes(title_text="Night Orders Placed Since Launch (8 Weeks)", dtick=1)
    fig.update_yaxes(title_text="Unique Active Night Customers", range=[0, float(freq_df["customers"].max()) * 1.18])
    return style_plotly_fig(fig, "Night Order Frequency (85.72% Repeat)", height=370)


def chart_scenario_comparison(scenarios_df: pd.DataFrame) -> go.Figure:
    """Plot Baseline vs Upside vs Downside total Night CM with profit/loss zone shading."""
    vals = scenarios_df["Total Night CM (₹)"]
    colors = [
        PALETTE["green"] if v > 0 else (PALETTE["amber"] if v > -800_000 else PALETTE["red"])
        for v in vals
    ]
    short_labels = []
    for s_name in scenarios_df["Scenario"]:
        if "Baseline" in s_name:
            short_labels.append("Observed Baseline<br>(8-Week Blend)")
        elif "Upside" in s_name:
            short_labels.append("Upside Reform<br>(₹25 Fee + 2 Hubs)")
        else:
            short_labels.append("Downside Stress<br>(₹0 Fee + ₹64 Rider)")
    y_max = max(float(vals.max()) * 1.45, 350_000.0)
    y_min = min(float(vals.min()) * 1.35, -350_000.0)
    fig = go.Figure()
    fig.add_hrect(y0=0, y1=y_max, fillcolor="rgba(52, 211, 153, 0.08)", line_width=0, layer="below")
    fig.add_hrect(y0=y_min, y1=0, fillcolor="rgba(251, 113, 133, 0.07)", line_width=0, layer="below")
    fig.add_trace(
        go.Bar(
            x=short_labels,
            y=vals,
            text=[f"₹{v:+,.0f}<br>(₹{cm:+.2f}/ord)" for v, cm in zip(vals, scenarios_df["Net CM / Order (₹)"])],
            textposition="outside",
            textfont=dict(color=PALETTE["ink"], size=11),
            marker=dict(color=colors, line=dict(color=PALETTE["ink"], width=1.4)),
            showlegend=False,
        )
    )
    fig.add_hline(y=0, line_dash="dash", line_color=PALETTE["lime"], line_width=1.8, annotation_text="Break-Even = ₹0", annotation_position="top left")
    fig.update_xaxes(tickangle=0)
    fig.update_yaxes(title_text="8-Week Night CM (₹)", range=[y_min, y_max])
    return style_plotly_fig(fig, "NightShift Scenarios (Sensitivity — Not a Forecast)", height=420)

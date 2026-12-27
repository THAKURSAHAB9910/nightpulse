"""NightPulse visual identity, dark-purple theme, animations, and Plotly styling helpers."""

from __future__ import annotations

import html
import plotly.graph_objects as go
import streamlit as st

PALETTE = {
    "bg": "#0E091A",
    "surface": "#150F26",
    "card": "#1D1535",
    "border": "#312554",
    "ink": "#F4F0FA",
    "muted": "#BDB2D6",
    "subtle": "#8D7FB0",
    "blue": "#A78BFA",
    "teal": "#2DD4BF",
    "amber": "#FBBF24",
    "red": "#FB7185",
    "green": "#34D399",
    "lime": "#D6F36A",
    "orange": "#FF754A",
}


def inject_theme_css() -> None:
    """Inject NightPulse Midnight Purple editorial styling and animation keyframes."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Caveat:wght@500;700&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Space+Grotesk:wght@500;600;700&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            color: {PALETTE['ink']};
        }}
        .stApp {{
            background-color: {PALETTE['bg']};
            background-image:
                radial-gradient(ellipse 68% 42% at 15% 0%, rgba(168, 85, 247, 0.16), transparent 65%),
                radial-gradient(ellipse 52% 35% at 88% 8%, rgba(45, 212, 191, 0.09), transparent 60%);
        }}
        .stMainBlockContainer,
        [data-testid="stMainBlockContainer"],
        [data-testid="stAppViewBlockContainer"] {{
            max-width: 100% !important;
            padding-left: 2.2rem !important;
            padding-right: 2.2rem !important;
        }}
        section[data-testid="stSidebar"] {{
            background-color: {PALETTE['surface']};
            border-right: 1px solid {PALETTE['border']};
        }}
        h1, h2, h3, .np-heading {{
            font-family: 'Space Grotesk', 'Inter', sans-serif !important;
            letter-spacing: -0.02em;
            color: {PALETTE['ink']};
        }}
        code, pre, .np-mono {{
            font-family: 'JetBrains Mono', monospace !important;
        }}
        .np-brand {{
            padding: 0.4rem 0 0.8rem 0;
            border-bottom: 1px solid {PALETTE['border']};
            margin-bottom: 0.8rem;
        }}
        .np-brand-title {{
            font-family: 'Space Grotesk', sans-serif;
            font-size: 1.38rem;
            font-weight: 700;
            letter-spacing: 0.09em;
            color: {PALETTE['ink']};
        }}
        .np-brand-tag {{
            font-size: 0.78rem;
            color: {PALETTE['blue']};
            margin-top: 0.15rem;
        }}
        .np-section-header {{
            padding-bottom: 0.65rem;
            border-bottom: 1px solid {PALETTE['border']};
            margin-bottom: 1.05rem;
        }}
        .np-kicker {{
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            font-size: 0.72rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.12em;
            color: {PALETTE['teal']};
            margin-bottom: 0.25rem;
        }}
        .np-kicker-dot {{
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: {PALETTE['lime']};
            display: inline-block;
            box-shadow: 0 0 8px {PALETTE['lime']};
        }}
        .np-title {{
            font-family: 'Space Grotesk', sans-serif;
            font-size: 1.85rem;
            font-weight: 700;
            color: {PALETTE['ink']};
            line-height: 1.15;
            margin: 0;
        }}
        .np-subtitle {{
            font-size: 0.94rem;
            color: {PALETTE['muted']};
            margin-top: 0.35rem;
        }}
        .np-kpi {{
            background: {PALETTE['card']};
            border: 1px solid {PALETTE['border']};
            border-radius: 10px;
            padding: 0.95rem 1.05rem;
            height: 100%;
            transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
        }}
        .np-kpi:hover {{
            transform: translateY(-2px);
            border-color: {PALETTE['blue']};
            box-shadow: 0 8px 22px rgba(168, 85, 247, 0.16);
        }}
        .np-kpi-label {{
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: {PALETTE['muted']};
            margin-bottom: 0.35rem;
        }}
        .np-kpi-value {{
            font-family: 'Space Grotesk', sans-serif;
            font-size: 1.55rem;
            font-weight: 700;
            color: {PALETTE['ink']};
            line-height: 1.15;
        }}
        .np-kpi-sub {{
            font-size: 0.78rem;
            color: {PALETTE['subtle']};
            margin-top: 0.3rem;
        }}
        .np-callout {{
            background: linear-gradient(135deg, rgba(167, 139, 250, 0.12), rgba(45, 212, 191, 0.07));
            border: 1px solid {PALETTE['border']};
            border-left: 4px solid {PALETTE['blue']};
            border-radius: 8px;
            padding: 1rem 1.15rem;
            margin-bottom: 1.1rem;
        }}
        .np-callout-amber {{
            background: rgba(251, 191, 36, 0.09);
            border: 1px solid rgba(251, 191, 36, 0.35);
            border-left: 4px solid {PALETTE['amber']};
            border-radius: 8px;
            padding: 0.85rem 1.05rem;
            margin-bottom: 1rem;
        }}
        .np-callout-red {{
            background: rgba(251, 113, 133, 0.10);
            border: 1px solid rgba(251, 113, 133, 0.35);
            border-left: 4px solid {PALETTE['red']};
            border-radius: 8px;
            padding: 0.85rem 1.05rem;
            margin-bottom: 1rem;
        }}
        .np-callout-green {{
            background: rgba(52, 211, 153, 0.09);
            border: 1px solid rgba(52, 211, 153, 0.35);
            border-left: 4px solid {PALETTE['green']};
            border-radius: 8px;
            padding: 0.85rem 1.05rem;
            margin-bottom: 1rem;
        }}
        .stTabs [data-baseweb="tab-list"] {{
            gap: 0.4rem;
            border-bottom: 1px solid {PALETTE['border']};
        }}
        .stTabs [data-baseweb="tab"] {{
            background-color: {PALETTE['surface']};
            border: 1px solid {PALETTE['border']};
            border-radius: 6px 6px 0 0;
            color: {PALETTE['muted']};
            padding: 0.45rem 0.9rem;
            transition: background-color 0.18s ease, color 0.18s ease;
        }}
        .stTabs [aria-selected="true"] {{
            background-color: {PALETTE['card']} !important;
            color: {PALETTE['blue']} !important;
            border-bottom-color: {PALETTE['blue']} !important;
        }}
        .np-illo-card {{
            background: linear-gradient(180deg, rgba(29, 21, 53, 0.96) 0%, rgba(21, 15, 38, 0.98) 100%);
            border: 1.5px solid rgba(167, 139, 250, 0.45);
            border-radius: 14px;
            padding: 0.55rem 0.72rem;
            margin: 0.2rem 0 1.05rem 0;
            overflow: hidden;
            box-shadow:
                inset 0 1px 0 rgba(244, 240, 250, 0.12),
                0 12px 30px rgba(7, 4, 16, 0.55),
                0 0 22px rgba(167, 139, 250, 0.14);
            transition: border-color 0.22s ease, box-shadow 0.22s ease;
        }}
        .np-illo-card:hover {{
            border-color: rgba(45, 212, 191, 0.65);
            box-shadow:
                inset 0 1px 0 rgba(244, 240, 250, 0.18),
                0 14px 34px rgba(7, 4, 16, 0.62),
                0 0 26px rgba(45, 212, 191, 0.16);
        }}
        .np-micro-card {{
            background: {PALETTE['card']};
            border: 1.25px solid rgba(45, 212, 191, 0.42);
            border-radius: 10px;
            padding: 0.38rem 0.6rem;
            margin: 0.35rem 0 0.85rem 0;
            overflow: hidden;
            box-shadow: 0 6px 18px rgba(7, 4, 16, 0.42), 0 0 14px rgba(45, 212, 191, 0.10);
        }}
        [data-testid="stPlotlyChart"] {{
            background: linear-gradient(180deg, rgba(29, 21, 53, 0.94) 0%, rgba(21, 15, 38, 0.96) 100%);
            border: 1.5px solid rgba(167, 139, 250, 0.42);
            border-radius: 14px;
            padding: 0.65rem 0.75rem 0.35rem 0.75rem;
            margin: 0.25rem 0 1rem 0;
            box-shadow:
                inset 0 1px 0 rgba(244, 240, 250, 0.10),
                0 12px 30px rgba(7, 4, 16, 0.52),
                0 0 20px rgba(167, 139, 250, 0.12);
            transition: border-color 0.22s ease, box-shadow 0.22s ease;
        }}
        [data-testid="stPlotlyChart"]:hover {{
            border-color: rgba(45, 212, 191, 0.62);
            box-shadow:
                inset 0 1px 0 rgba(244, 240, 250, 0.16),
                0 14px 34px rgba(7, 4, 16, 0.60),
                0 0 24px rgba(45, 212, 191, 0.15);
        }}
        .np-illo-card svg, .np-micro-card svg, .np-sidebar-illo svg {{
            display: block;
            width: 100%;
            height: auto;
        }}
        .np-sidebar-illo {{
            margin: 0.35rem 0 0.55rem 0;
        }}
        .np-hand {{
            font-family: 'Caveat', 'Segoe Print', cursive;
            font-weight: 600;
        }}
        .np-mono-svg {{
            font-family: 'JetBrains Mono', monospace;
        }}

        /* Animated Editorial Storytelling System */
        @media (prefers-reduced-motion: no-preference) {{
            .np-section-header, .np-illo-card, .np-callout, .np-callout-amber, .np-kpi {{
                animation: npFadeSlideIn 0.48s cubic-bezier(0.22, 1, 0.36, 1) both;
            }}
            .np-kicker-dot {{
                animation: npBeaconPulse 2.4s ease-in-out infinite;
            }}
            .np-route-flow {{
                stroke-dasharray: 8 6;
                animation: npDashFlow 10s linear infinite;
            }}
            .np-route-flow-fast {{
                stroke-dasharray: 6 5;
                animation: npDashFlow 6.5s linear infinite;
            }}
            .np-route-flow-reverse {{
                stroke-dasharray: 6 6;
                animation: npDashFlowReverse 9s linear infinite;
            }}
            .np-route-flow-slow {{
                stroke-dasharray: 5 7;
                animation: npDashFlow 18s linear infinite;
            }}
            .np-scooter-bob {{
                animation: npScooterBob 2.8s ease-in-out infinite;
            }}
            .np-scooter-cruise {{
                animation: npScooterCruise 6.8s ease-in-out infinite;
            }}
            .np-beacon-pulse {{
                animation: npBeaconPulse 2.6s ease-in-out infinite;
            }}
            .np-beacon-pulse-alt {{
                animation: npBeaconPulse 2.6s ease-in-out 1.3s infinite;
            }}
            .np-parcel-float {{
                animation: npParcelFloat 3.6s ease-in-out infinite;
            }}
            .np-clock-sweep {{
                transform-box: fill-box;
                transform-origin: 50% 90%;
                animation: npClockSweep 8s linear infinite;
            }}
            .np-seesaw-tilt {{
                transform-box: fill-box;
                transform-origin: 50% 50%;
                animation: npSeesawTilt 4.8s ease-in-out infinite;
            }}
            .np-magnifier-scan {{
                transform-box: fill-box;
                transform-origin: center;
                animation: npMagnifierScan 4.5s ease-in-out infinite;
            }}
            .np-line-draw {{
                stroke-dasharray: 320;
                stroke-dashoffset: 320;
                animation: npStrokeDraw 2.2s ease-out forwards;
            }}
            .np-circle-draw {{
                stroke-dasharray: 380;
                stroke-dashoffset: 380;
                animation: npStrokeDraw 2.4s ease-out 0.35s forwards;
            }}
            .np-node-pop {{
                transform-box: fill-box;
                transform-origin: center;
                animation: npNodePulseScale 3.2s ease-in-out infinite;
            }}
        }}
        @keyframes npFadeSlideIn {{
            from {{ opacity: 0; transform: translateY(8px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        @keyframes npDashFlow {{
            to {{ stroke-dashoffset: -140; }}
        }}
        @keyframes npDashFlowReverse {{
            to {{ stroke-dashoffset: 140; }}
        }}
        @keyframes npScooterBob {{
            0%, 100% {{ transform: translateY(0px); }}
            50% {{ transform: translateY(-2.5px); }}
        }}
        @keyframes npScooterCruise {{
            0%, 100% {{ transform: translate(0px, 0px); }}
            25% {{ transform: translate(18px, -2px); }}
            50% {{ transform: translate(34px, 0.5px); }}
            75% {{ transform: translate(16px, -2px); }}
        }}
        @keyframes npBeaconPulse {{
            0%, 100% {{ opacity: 0.42; }}
            50% {{ opacity: 1.0; }}
        }}
        @keyframes npParcelFloat {{
            0%, 100% {{ transform: translateY(0px); }}
            50% {{ transform: translateY(-3.5px); }}
        }}
        @keyframes npClockSweep {{
            from {{ transform: rotate(0deg); }}
            to {{ transform: rotate(360deg); }}
        }}
        @keyframes npSeesawTilt {{
            0%, 100% {{ transform: rotate(-2.5deg); }}
            50% {{ transform: rotate(3.5deg); }}
        }}
        @keyframes npMagnifierScan {{
            0%, 100% {{ transform: translate(0px, 0px); }}
            50% {{ transform: translate(-18px, 6px); }}
        }}
        @keyframes npStrokeDraw {{
            to {{ stroke-dashoffset: 0; }}
        }}
        @keyframes npNodePulseScale {{
            0%, 100% {{ transform: scale(1); opacity: 0.85; }}
            50% {{ transform: scale(1.22); opacity: 1; }}
        }}
        @media (max-width: 768px) {{
            .stMainBlockContainer,
            [data-testid="stMainBlockContainer"],
            [data-testid="stAppViewBlockContainer"] {{
                padding-left: 0.9rem !important;
                padding-right: 0.9rem !important;
            }}
            .np-illo-card {{
                padding: 0.3rem 0.35rem;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(kicker: str, title: str, subtitle: str) -> None:
    """Render an editorial section header with a subtle midnight pulse indicator."""
    st.markdown(
        f"""
        <div class="np-section-header">
            <div class="np-kicker"><span class="np-kicker-dot"></span>{html.escape(kicker)}</div>
            <h1 class="np-title">{html.escape(title)}</h1>
            <div class="np-subtitle">{html.escape(subtitle)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, subtext: str, accent: str | None = None) -> None:
    """Render a high-contrast KPI card."""
    color = accent or PALETTE["ink"]
    st.markdown(
        f"""
        <div class="np-kpi">
            <div class="np-kpi-label">{html.escape(label)}</div>
            <div class="np-kpi-value" style="color:{color};">{html.escape(value)}</div>
            <div class="np-kpi-sub">{html.escape(subtext)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_plotly_fig(fig: go.Figure, title: str = "", height: int = 410) -> go.Figure:
    """Apply consistent NightPulse Midnight Purple highlighted diagram styling to any Plotly figure."""
    fig.update_layout(
        title=dict(
            text=f"<b>{title}</b>" if title else "",
            font=dict(family="Space Grotesk, sans-serif", size=15, color=PALETTE["ink"]),
            x=0.01,
            xanchor="left",
            y=0.97,
            yanchor="top",
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(21, 15, 38, 0.88)",
        font=dict(family="Inter, sans-serif", size=12, color=PALETTE["muted"]),
        height=height,
        margin=dict(l=56, r=60, t=102 if title else 44, b=52),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0.0,
            bgcolor="rgba(29, 21, 53, 0.78)",
            bordercolor="rgba(167, 139, 250, 0.35)",
            borderwidth=1,
            font=dict(color=PALETTE["ink"], size=11),
        ),
        xaxis=dict(gridcolor="rgba(167,139,250,0.16)", zerolinecolor=PALETTE["border"], linecolor=PALETTE["border"]),
        yaxis=dict(gridcolor="rgba(167,139,250,0.16)", zerolinecolor=PALETTE["border"], linecolor=PALETTE["border"]),
    )
    return fig

"""NightPulse visual identity, custom CSS, and Plotly styling helpers."""

from __future__ import annotations

import html
import plotly.graph_objects as go
import streamlit as st

PALETTE = {
    "bg": "#0B0F14",
    "surface": "#121821",
    "card": "#171F2B",
    "border": "#263242",
    "ink": "#F3EFEA",
    "muted": "#B4AEA6",
    "subtle": "#7D8896",
    "blue": "#38BDF8",
    "teal": "#14B8A6",
    "amber": "#F59E0B",
    "red": "#EF4444",
    "green": "#10B981",
}


def inject_theme_css() -> None:
    """Inject NightPulse editorial graphite styling and responsive layout rules."""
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
            font-size: 1.35rem;
            font-weight: 700;
            letter-spacing: 0.08em;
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
            margin-bottom: 1.1rem;
        }}
        .np-kicker {{
            font-size: 0.72rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.12em;
            color: {PALETTE['teal']};
            margin-bottom: 0.25rem;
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
            background: linear-gradient(135deg, rgba(56, 189, 248, 0.08), rgba(20, 184, 166, 0.06));
            border: 1px solid {PALETTE['border']};
            border-left: 4px solid {PALETTE['blue']};
            border-radius: 8px;
            padding: 1rem 1.15rem;
            margin-bottom: 1.1rem;
        }}
        .np-callout-amber {{
            background: rgba(245, 158, 11, 0.08);
            border: 1px solid rgba(245, 158, 11, 0.35);
            border-left: 4px solid {PALETTE['amber']};
            border-radius: 8px;
            padding: 0.85rem 1.05rem;
            margin-bottom: 1rem;
        }}
        .np-callout-red {{
            background: rgba(239, 68, 68, 0.08);
            border: 1px solid rgba(239, 68, 68, 0.35);
            border-left: 4px solid {PALETTE['red']};
            border-radius: 8px;
            padding: 0.85rem 1.05rem;
            margin-bottom: 1rem;
        }}
        .np-callout-green {{
            background: rgba(16, 185, 129, 0.08);
            border: 1px solid rgba(16, 185, 129, 0.35);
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
        }}
        .stTabs [aria-selected="true"] {{
            background-color: {PALETTE['card']} !important;
            color: {PALETTE['blue']} !important;
            border-bottom-color: {PALETTE['blue']} !important;
        }}
        .np-illo-card {{
            background: {PALETTE['surface']};
            border: 1px solid {PALETTE['border']};
            border-radius: 12px;
            padding: 0.45rem 0.65rem;
            margin: 0.15rem 0 0.95rem 0;
            overflow: hidden;
        }}
        .np-micro-card {{
            background: {PALETTE['card']};
            border: 1px solid {PALETTE['border']};
            border-radius: 10px;
            padding: 0.35rem 0.55rem;
            margin: 0.35rem 0 0.75rem 0;
            overflow: hidden;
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
        @media (prefers-reduced-motion: no-preference) {{
            .np-route-flow {{
                stroke-dasharray: 7 6;
                animation: npDashFlow 14s linear infinite;
            }}
            .np-route-flow-slow {{
                stroke-dasharray: 5 6;
                animation: npDashFlow 22s linear infinite;
            }}
            .np-scooter-bob {{
                animation: npScooterBob 3.6s ease-in-out infinite;
            }}
            .np-beacon-pulse {{
                animation: npBeaconPulse 3.2s ease-in-out infinite;
            }}
            .np-parcel-float {{
                animation: npParcelFloat 4.4s ease-in-out infinite;
            }}
        }}
        @keyframes npDashFlow {{
            to {{ stroke-dashoffset: -130; }}
        }}
        @keyframes npScooterBob {{
            0%, 100% {{ transform: translateY(0px); }}
            50% {{ transform: translateY(-2.5px); }}
        }}
        @keyframes npBeaconPulse {{
            0%, 100% {{ opacity: 0.45; }}
            50% {{ opacity: 1.0; }}
        }}
        @keyframes npParcelFloat {{
            0%, 100% {{ transform: translateY(0px); }}
            50% {{ transform: translateY(-3px); }}
        }}
        @media (max-width: 768px) {{
            .np-illo-card {{
                padding: 0.3rem 0.35rem;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(kicker: str, title: str, subtitle: str) -> None:
    """Render an editorial section header."""
    st.markdown(
        f"""
        <div class="np-section-header">
            <div class="np-kicker">{html.escape(kicker)}</div>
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


def style_plotly_fig(fig: go.Figure, title: str = "", height: int = 390) -> go.Figure:
    """Apply consistent NightPulse graphite theme to any Plotly figure."""
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(family="Space Grotesk, sans-serif", size=15, color=PALETTE["ink"]),
            x=0.01,
            xanchor="left",
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=PALETTE["card"],
        font=dict(family="Inter, sans-serif", size=12, color=PALETTE["muted"]),
        height=height,
        margin=dict(l=52, r=42, t=78 if title else 36, b=48),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.01,
            xanchor="left",
            x=0.0,
            bgcolor="rgba(0,0,0,0)",
            bordercolor=PALETTE["border"],
            font=dict(color=PALETTE["muted"], size=11),
        ),
        xaxis=dict(gridcolor="rgba(38,50,66,0.55)", zerolinecolor=PALETTE["border"], linecolor=PALETTE["border"]),
        yaxis=dict(gridcolor="rgba(38,50,66,0.55)", zerolinecolor=PALETTE["border"], linecolor=PALETTE["border"]),
    )
    return fig

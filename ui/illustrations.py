"""Midnight Dispatch editorial SVG illustrations, hand-drawn doodles, and motion CSS.

This module provides section-specific, logistics- and finance-grounded vector artwork
using the Midnight Dispatch palette (#101C2C, #1C3042, #FF754A, #D6F36A, #42C6B5, #F4F0E6).
"""

from __future__ import annotations

import streamlit as st

MD = {
    "navy": "#101C2C",
    "slate": "#1C3042",
    "orange": "#FF754A",
    "lime": "#D6F36A",
    "teal": "#42C6B5",
    "cloud": "#F4F0E6",
    "muted": "#8FA3B8",
}


def _render_svg_card(svg_markup: str, aria_label: str) -> None:
    """Render a compact single-line inline SVG via st.markdown (preserves SVG DOM via rehype-raw)."""
    clean_svg = " ".join(svg_markup.splitlines()).strip()
    st.markdown(
        f'<div class="np-illo-card" role="img" aria-label="{aria_label}">{clean_svg}</div>',
        unsafe_allow_html=True,
    )


def render_sidebar_dispatch_doodle() -> None:
    """Compact Midnight Dispatch scooter & midnight-clock doodle for the sidebar header."""
    svg = (
        f'<svg viewBox="0 0 240 44" xmlns="http://www.w3.org/2000/svg">'
        f'<rect x="1" y="1" width="238" height="42" rx="8" fill="{MD["navy"]}" stroke="{MD["slate"]}" stroke-width="1"/>'
        f'<path d="M12 34 Q 80 28, 145 33 T 228 31" fill="none" stroke="{MD["teal"]}" stroke-width="1.6" class="np-route-flow"/>'
        # Crescent moon + stars
        f'<path d="M26 11 A7 7 0 1 0 34 20 A5.5 5.5 0 1 1 26 11 Z" fill="{MD["lime"]}" opacity="0.9"/>'
        f'<circle cx="44" cy="12" r="1.2" fill="{MD["cloud"]}" opacity="0.6"/>'
        f'<circle cx="54" cy="16" r="1" fill="{MD["teal"]}" opacity="0.8"/>'
        # Mini courier scooter + crate (outer g holds coordinates, inner g animates cleanly)
        f'<g transform="translate(88, 11)"><g class="np-scooter-bob">'
        f'<circle cx="6" cy="18" r="4.2" fill="none" stroke="{MD["cloud"]}" stroke-width="1.6"/>'
        f'<circle cx="24" cy="18" r="4.2" fill="none" stroke="{MD["cloud"]}" stroke-width="1.6"/>'
        f'<path d="M6 18 L12 12 L21 12 L24 18 M19 12 L17 5 L22 5" fill="none" stroke="{MD["orange"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<rect x="2" y="6" width="8" height="6" rx="1.2" fill="{MD["teal"]}" stroke="{MD["navy"]}" stroke-width="0.8"/>'
        f'<path d="M27 11 L36 9 L27 14 Z" fill="{MD["lime"]}" opacity="0.35"/>'
        f'</g></g>'
        # Midnight window pill
        f'<rect x="148" y="9" width="80" height="20" rx="5" fill="{MD["slate"]}" stroke="{MD["teal"]}" stroke-width="0.9"/>'
        f'<text x="188" y="22.5" text-anchor="middle" fill="{MD["cloud"]}" font-size="10" class="np-mono-svg">00:00–04:00</text>'
        f'</svg>'
    )
    clean_svg = " ".join(svg.splitlines()).strip()
    st.markdown(f'<div class="np-sidebar-illo">{clean_svg}</div>', unsafe_allow_html=True)


def render_pulse_illustration() -> None:
    """Section A: Midnight skyline, scooter dispatch, grocery bag, clock, demand vs profit notes."""
    svg = (
        f'<svg viewBox="0 0 1120 152" xmlns="http://www.w3.org/2000/svg">'
        # Ambient grid & night horizon
        f'<defs>'
        f'<marker id="arrowOrangeA" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
        f'<path d="M 0 1 L 8 5 L 0 9 z" fill="{MD["orange"]}"/></marker>'
        f'<marker id="arrowTealA" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
        f'<path d="M 0 1 L 8 5 L 0 9 z" fill="{MD["teal"]}"/></marker>'
        f'</defs>'
        # Midnight sky stars & crescent moon
        f'<path d="M40 24 A12 12 0 1 0 54 38 A9.5 9.5 0 1 1 40 24 Z" fill="{MD["lime"]}"/>'
        f'<circle cx="92" cy="24" r="1.6" fill="{MD["cloud"]}" opacity="0.65"/>'
        f'<circle cx="170" cy="18" r="1.4" fill="{MD["teal"]}" opacity="0.75"/>'
        f'<circle cx="490" cy="20" r="1.5" fill="{MD["cloud"]}" opacity="0.5"/>'
        f'<circle cx="660" cy="16" r="1.8" fill="{MD["lime"]}" opacity="0.65"/>'
        f'<circle cx="950" cy="22" r="1.4" fill="{MD["cloud"]}" opacity="0.5"/>'
        # Dark Store Hub (Left)
        f'<g transform="translate(36, 56)">'
        f'<rect x="0" y="14" width="112" height="58" rx="4" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.5"/>'
        f'<path d="M-4 14 L56 -4 L116 14 Z" fill="{MD["navy"]}" stroke="{MD["teal"]}" stroke-width="1.6"/>'
        f'<path d="M4 14 L4 24 L26 24 L26 14 M26 14 L26 24 L48 24 L48 14 M48 14 L48 24 L70 24 L70 14 M70 14 L70 24 L92 24 L92 14 M92 14 L92 24 L108 24 L108 14" fill="none" stroke="{MD["teal"]}" stroke-width="1.4"/>'
        f'<rect x="14" y="36" width="32" height="36" rx="2" fill="{MD["navy"]}" stroke="{MD["teal"]}" stroke-width="1.2"/>'
        f'<rect x="58" y="34" width="40" height="22" rx="2" fill="{MD["navy"]}" stroke="{MD["lime"]}" stroke-width="1.1"/>'
        f'<text x="78" y="48" text-anchor="middle" fill="{MD["lime"]}" font-size="8.5" class="np-mono-svg">HUB 00-04</text>'
        f'<text x="56" y="86" text-anchor="middle" fill="{MD["muted"]}" font-size="9" class="np-mono-svg">DARK STORE</text>'
        f'</g>'
        # Grocery bag & parcel doodle near hub
        f'<g transform="translate(178, 72)"><g class="np-parcel-float">'
        f'<path d="M8 10 L36 10 L40 44 L4 44 Z" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.5" stroke-linejoin="round"/>'
        f'<path d="M14 10 C14 1, 30 1, 30 10" fill="none" stroke="{MD["teal"]}" stroke-width="1.6"/>'
        f'<path d="M13 10 L16 3 M23 10 L26 4" stroke="{MD["lime"]}" stroke-width="1.5" stroke-linecap="round"/>'
        f'<rect x="34" y="24" width="22" height="20" rx="2" fill="{MD["navy"]}" stroke="{MD["orange"]}" stroke-width="1.5"/>'
        f'<line x1="34" y1="32" x2="56" y2="32" stroke="{MD["orange"]}" stroke-width="1.1"/>'
        f'</g></g>'
        # Dashed Delivery Road & Moving Scooter
        f'<path d="M150 128 Q 335 110, 520 126 T 825 122" fill="none" stroke="{MD["slate"]}" stroke-width="12" stroke-linecap="round" opacity="0.7"/>'
        f'<path d="M150 128 Q 335 110, 520 126 T 825 122" fill="none" stroke="{MD["teal"]}" stroke-width="2" class="np-route-flow"/>'
        # Animated Scooter Rider
        f'<g transform="translate(320, 74)"><g class="np-scooter-bob">'
        f'<circle cx="14" cy="40" r="8" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="2"/>'
        f'<circle cx="52" cy="40" r="8" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="2"/>'
        f'<path d="M14 40 L24 28 L42 28 L52 40 M42 28 L38 14 L46 12" fill="none" stroke="{MD["orange"]}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<rect x="4" y="15" width="17" height="14" rx="2" fill="{MD["teal"]}" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<circle cx="31" cy="11" r="4.5" fill="{MD["cloud"]}" stroke="{MD["orange"]}" stroke-width="1.5"/>'
        f'<path d="M27 16 L24 27 L35 27" fill="none" stroke="{MD["cloud"]}" stroke-width="2" stroke-linecap="round"/>'
        f'<polygon points="50,15 80,6 80,24" fill="{MD["lime"]}" opacity="0.22"/>'
        f'</g></g>'
        # Clock showing 00:00-04:00 IST
        f'<g transform="translate(465, 24)">'
        f'<circle cx="28" cy="28" r="22" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.6"/>'
        f'<path d="M28 6 A22 22 0 0 1 47 39" fill="none" stroke="{MD["orange"]}" stroke-width="4" stroke-linecap="round"/>'
        f'<line x1="28" y1="28" x2="28" y2="14" stroke="{MD["lime"]}" stroke-width="2" stroke-linecap="round"/>'
        f'<line x1="28" y1="28" x2="40" y2="33" stroke="{MD["cloud"]}" stroke-width="1.6" stroke-linecap="round"/>'
        f'<circle cx="28" cy="28" r="2.2" fill="{MD["orange"]}"/>'
        f'<text x="28" y="62" text-anchor="middle" fill="{MD["lime"]}" font-size="9.5" class="np-mono-svg">00:00–04:00 IST</text>'
        f'</g>'
        # Midnight Skyline with illuminated apartment windows (Center-Right)
        f'<g transform="translate(565, 36)">'
        f'<rect x="0" y="24" width="44" height="68" fill="{MD["slate"]}" stroke="{MD["muted"]}" stroke-width="1.2"/>'
        f'<rect x="48" y="8" width="54" height="84" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'<rect x="106" y="30" width="46" height="62" fill="{MD["slate"]}" stroke="{MD["muted"]}" stroke-width="1.2"/>'
        f'<rect x="156" y="16" width="58" height="76" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'<rect x="218" y="36" width="40" height="56" fill="{MD["slate"]}" stroke="{MD["muted"]}" stroke-width="1.2"/>'
        # Lit Apartment Windows
        f'<rect x="10" y="36" width="8" height="9" fill="{MD["lime"]}" class="np-beacon-pulse"/>'
        f'<rect x="26" y="54" width="8" height="9" fill="{MD["teal"]}"/>'
        f'<rect x="58" y="20" width="10" height="10" fill="{MD["lime"]}"/>'
        f'<rect x="80" y="20" width="10" height="10" fill="{MD["slate"]}"/>'
        f'<rect x="58" y="40" width="10" height="10" fill="{MD["orange"]}" class="np-beacon-pulse"/>'
        f'<rect x="80" y="40" width="10" height="10" fill="{MD["lime"]}"/>'
        f'<rect x="116" y="42" width="9" height="9" fill="{MD["teal"]}"/>'
        f'<rect x="168" y="28" width="10" height="10" fill="{MD["lime"]}"/>'
        f'<rect x="190" y="46" width="10" height="10" fill="{MD["orange"]}"/>'
        f'<rect x="228" y="48" width="8" height="9" fill="{MD["lime"]}"/>'
        f'</g>'
        # Editorial Demand vs Profit Annotations (Right)
        f'<g transform="translate(848, 22)">'
        f'<path d="M-20 55 Q -5 30, 12 30" fill="none" stroke="{MD["teal"]}" stroke-width="1.6" marker-end="url(#arrowTealA)"/>'
        f'<text x="18" y="30" fill="{MD["teal"]}" font-size="18" class="np-hand">Real night demand: 16.89%</text>'
        f'<line x1="18" y1="35" x2="215" y2="34" stroke="{MD["teal"]}" stroke-width="1.5" stroke-dasharray="4 3"/>'
        f'<path d="M-16 86 Q 4 86, 18 82" fill="none" stroke="{MD["orange"]}" stroke-width="1.6" marker-end="url(#arrowOrangeA)"/>'
        f'<ellipse cx="122" cy="80" rx="100" ry="18" fill="none" stroke="{MD["orange"]}" stroke-width="1.8" stroke-dasharray="260 12" transform="rotate(-1.5 122 80)"/>'
        f'<text x="122" y="85" text-anchor="middle" fill="{MD["orange"]}" font-size="18" class="np-hand">But CM: −₹24.36 / order!</text>'
        f'<text x="122" y="114" text-anchor="middle" fill="{MD["cloud"]}" font-size="9.5" class="np-mono-svg">896 STORE-NIGHTS · 29,343 ORDERS</text>'
        f'</g>'
        f'</svg>'
    )
    _render_svg_card(svg, "Midnight Dispatch cityscape, courier scooter on dashed night route, 00:00-04:00 clock, and demand versus profit callouts")


def render_economics_illustration() -> None:
    """Section B: Cost-flow receipt sketches, rider/packaging/store doodles, P&L ledger callouts."""
    svg = (
        f'<svg viewBox="0 0 1120 148" xmlns="http://www.w3.org/2000/svg">'
        f'<defs>'
        f'<marker id="arrowLimeB" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L8 5 L0 9 z" fill="{MD["lime"]}"/></marker>'
        f'<marker id="arrowOrangeB" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L8 5 L0 9 z" fill="{MD["orange"]}"/></marker>'
        f'</defs>'
        # 1. Ledger / Net Revenue Receipt (Left)
        f'<g transform="translate(26, 16)">'
        f'<path d="M0 6 L168 6 L168 112 L156 105 L144 112 L132 105 L120 112 L108 105 L96 112 L84 105 L72 112 L60 105 L48 112 L36 105 L24 112 L12 105 L0 112 Z" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'<text x="84" y="25" text-anchor="middle" fill="{MD["teal"]}" font-size="9.5" class="np-mono-svg">UNIT LEDGER (NIGHT)</text>'
        f'<line x1="14" y1="33" x2="154" y2="33" stroke="{MD["muted"]}" stroke-width="0.9" stroke-dasharray="3 2"/>'
        f'<text x="14" y="49" fill="{MD["cloud"]}" font-size="9.5" class="np-mono-svg">22% Margin   +₹99.29</text>'
        f'<text x="14" y="65" fill="{MD["cloud"]}" font-size="9.5" class="np-mono-svg">Deliv. Fee   +₹11.58</text>'
        f'<line x1="14" y1="74" x2="154" y2="74" stroke="{MD["lime"]}" stroke-width="1.1"/>'
        f'<text x="14" y="92" fill="{MD["lime"]}" font-size="10.5" font-weight="bold" class="np-mono-svg">Net Rev      ₹110.87</text>'
        f'</g>'
        # Curved flow arrow
        f'<path d="M204 68 Q 238 42, 268 66" fill="none" stroke="{MD["lime"]}" stroke-width="1.8" class="np-route-flow" marker-end="url(#arrowLimeB)"/>'
        # 2. Cost Bucket 1: Rider
        f'<g transform="translate(278, 22)">'
        f'<rect x="0" y="0" width="150" height="98" rx="8" fill="{MD["navy"]}" stroke="{MD["orange"]}" stroke-width="1.4" stroke-dasharray="5 3"/>'
        f'<circle cx="34" cy="36" r="14" fill="none" stroke="{MD["cloud"]}" stroke-width="1.6"/>'
        f'<path d="M20 36 C20 22, 48 22, 48 36 Z" fill="{MD["orange"]}" opacity="0.85"/>'
        f'<text x="60" y="34" fill="{MD["cloud"]}" font-size="10" class="np-mono-svg">RIDER SURGE</text>'
        f'<text x="60" y="50" fill="{MD["orange"]}" font-size="13" font-weight="bold" class="np-mono-svg">−₹58.00</text>'
        f'<text x="75" y="80" text-anchor="middle" fill="{MD["muted"]}" font-size="15" class="np-hand">vs ₹34.81 daytime</text>'
        f'</g>'
        f'<text x="444" y="76" fill="{MD["orange"]}" font-size="20" class="np-hand">−</text>'
        # 3. Cost Bucket 2: Packaging
        f'<g transform="translate(464, 22)">'
        f'<rect x="0" y="0" width="136" height="98" rx="8" fill="{MD["navy"]}" stroke="{MD["teal"]}" stroke-width="1.4"/>'
        f'<polygon points="22,34 40,24 58,34 40,44" fill="{MD["teal"]}" opacity="0.35" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'<polygon points="22,34 40,44 40,62 22,52" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'<polygon points="58,34 40,44 40,62 58,52" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'<text x="68" y="36" fill="{MD["cloud"]}" font-size="10" class="np-mono-svg">PACKAGING</text>'
        f'<text x="68" y="52" fill="{MD["teal"]}" font-size="13" font-weight="bold" class="np-mono-svg">−₹7.00</text>'
        f'<text x="68" y="82" text-anchor="middle" fill="{MD["lime"]}" font-size="15" class="np-hand">Var CM = +₹45.87</text>'
        f'</g>'
        f'<text x="615" y="76" fill="{MD["orange"]}" font-size="20" class="np-hand">−</text>'
        # 4. Cost Bucket 3: Store Fixed Cost
        f'<g transform="translate(634, 20)">'
        f'<rect x="0" y="0" width="186" height="102" rx="8" fill="{MD["slate"]}" stroke="{MD["orange"]}" stroke-width="1.6"/>'
        f'<rect x="14" y="22" width="38" height="34" rx="2" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'<path d="M12 22 L33 10 L54 22 Z" fill="{MD["orange"]}" opacity="0.85"/>'
        f'<text x="64" y="32" fill="{MD["cloud"]}" font-size="9.5" class="np-mono-svg">STORE NIGHT FIXED</text>'
        f'<text x="64" y="49" fill="{MD["orange"]}" font-size="13" font-weight="bold" class="np-mono-svg">−₹70.23 / ord</text>'
        f'<text x="93" y="76" text-anchor="middle" fill="{MD["cloud"]}" font-size="14" class="np-hand">₹2,300 × 896 store-nights</text>'
        f'<text x="93" y="92" text-anchor="middle" fill="{MD["muted"]}" font-size="8.5" class="np-mono-svg">INCL. 0-ORDER GUARD</text>'
        f'</g>'
        # Arrow into P&L Outcome
        f'<path d="M830 70 Q 856 70, 878 70" fill="none" stroke="{MD["orange"]}" stroke-width="2" marker-end="url(#arrowOrangeB)"/>'
        # 5. Profit vs Loss Comparison Sketch (Right)
        f'<g transform="translate(888, 16)">'
        f'<rect x="0" y="0" width="206" height="114" rx="10" fill="{MD["navy"]}" stroke="{MD["slate"]}" stroke-width="1.4"/>'
        f'<text x="16" y="24" fill="{MD["muted"]}" font-size="9" class="np-mono-svg">DAY vs NIGHT CM / ORDER</text>'
        f'<rect x="16" y="34" width="108" height="16" rx="3" fill="{MD["lime"]}" opacity="0.9"/>'
        f'<text x="130" y="46" fill="{MD["lime"]}" font-size="11" font-weight="bold" class="np-mono-svg">+₹94.88 Day</text>'
        f'<rect x="16" y="60" width="38" height="16" rx="3" fill="{MD["orange"]}"/>'
        f'<ellipse cx="104" cy="68" rx="46" ry="13" fill="none" stroke="{MD["orange"]}" stroke-width="1.6"/>'
        f'<text x="104" y="72" text-anchor="middle" fill="{MD["orange"]}" font-size="11" font-weight="bold" class="np-mono-svg">−₹24.36</text>'
        f'<text x="16" y="99" fill="{MD["cloud"]}" font-size="15" class="np-hand">Fixed rent flips margin negative</text>'
        f'</g>'
        f'</svg>'
    )
    _render_svg_card(svg, "Unit-economics flow diagram: Net revenue ledger minus rider, packaging, and night store fixed cost")


def render_experiment_illustration() -> None:
    """Section C: Treatment vs control split-path routes, randomization diagram, lift callouts."""
    svg = (
        f'<svg viewBox="0 0 1120 152" xmlns="http://www.w3.org/2000/svg">'
        f'<defs>'
        f'<marker id="arrowTealC" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L8 5 L0 9 z" fill="{MD["teal"]}"/></marker>'
        f'<marker id="arrowLimeC" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L8 5 L0 9 z" fill="{MD["lime"]}"/></marker>'
        f'</defs>'
        # 1. Eligible Assigned Population (42,000 Users)
        f'<g transform="translate(26, 20)">'
        f'<rect x="0" y="0" width="190" height="110" rx="10" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'<text x="95" y="22" text-anchor="middle" fill="{MD["teal"]}" font-size="9.5" class="np-mono-svg">RANDOMIZATION UNIT</text>'
        # Dot grid representing users (including zero-order users)
        f'<circle cx="34" cy="44" r="4" fill="{MD["cloud"]}"/><circle cx="52" cy="44" r="4" fill="{MD["teal"]}"/>'
        f'<circle cx="70" cy="44" r="4" fill="{MD["cloud"]}"/><circle cx="88" cy="44" r="4" fill="{MD["orange"]}"/>'
        f'<circle cx="106" cy="44" r="4" fill="{MD["cloud"]}"/><circle cx="124" cy="44" r="4" fill="{MD["lime"]}"/>'
        f'<circle cx="142" cy="44" r="4" fill="{MD["cloud"]}"/><circle cx="160" cy="44" r="4" fill="{MD["cloud"]}"/>'
        f'<text x="95" y="72" text-anchor="middle" fill="{MD["cloud"]}" font-size="13" font-weight="bold" class="np-mono-svg">42,000 customer_id</text>'
        f'<text x="95" y="92" text-anchor="middle" fill="{MD["lime"]}" font-size="15" class="np-hand">Zero-order users preserved!</text>'
        f'</g>'
        # 50/50 Split Gate
        f'<circle cx="268" cy="75" r="20" fill="{MD["navy"]}" stroke="{MD["lime"]}" stroke-width="1.8"/>'
        f'<text x="268" y="79" text-anchor="middle" fill="{MD["lime"]}" font-size="11" font-weight="bold" class="np-mono-svg">50/50</text>'
        f'<line x1="216" y1="75" x2="246" y2="75" stroke="{MD["cloud"]}" stroke-width="1.6"/>'
        # Split Path Upper: Free Delivery Treatment
        f'<path d="M288 68 C 335 28, 385 28, 434 36" fill="none" stroke="{MD["teal"]}" stroke-width="2.2" class="np-route-flow" marker-end="url(#arrowTealC)"/>'
        f'<g transform="translate(442, 12)">'
        f'<rect x="0" y="0" width="308" height="54" rx="8" fill="{MD["navy"]}" stroke="{MD["teal"]}" stroke-width="1.6"/>'
        f'<text x="12" y="21" fill="{MD["teal"]}" font-size="10.5" font-weight="bold" class="np-mono-svg">TREATMENT · ₹0 FEE (n=21,098)</text>'
        f'<text x="12" y="40" fill="{MD["cloud"]}" font-size="10.5" class="np-mono-svg">0.7467 ord/user</text>'
        f'<text x="128" y="40" fill="{MD["lime"]}" font-size="14" class="np-hand">+14.85% lift · −33.1% CM</text>'
        f'</g>'
        # Split Path Lower: Control ₹25
        f'<path d="M288 84 C 335 120, 385 120, 434 112" fill="none" stroke="{MD["lime"]}" stroke-width="2" stroke-dasharray="4 3" marker-end="url(#arrowLimeC)"/>'
        f'<g transform="translate(442, 84)">'
        f'<rect x="0" y="0" width="308" height="54" rx="8" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'<text x="12" y="21" fill="{MD["cloud"]}" font-size="10.5" font-weight="bold" class="np-mono-svg">CONTROL · ₹25 FEE (n=20,902)</text>'
        f'<text x="12" y="40" fill="{MD["cloud"]}" font-size="10.5" class="np-mono-svg">0.6501 ord/user</text>'
        f'<text x="134" y="40" fill="{MD["teal"]}" font-size="14" class="np-hand">+₹38.44 var CM / user</text>'
        f'</g>'
        # Statistical Measurement & Novelty Decay Doodle (Right)
        f'<g transform="translate(768, 14)">'
        f'<rect x="0" y="0" width="326" height="122" rx="10" fill="{MD["slate"]}" stroke="{MD["slate"]}" stroke-width="1.4"/>'
        f'<text x="14" y="20" fill="{MD["lime"]}" font-size="9.5" class="np-mono-svg">WELCH t = 6.39 · p = 1.66e-10 · 95% CI</text>'
        # Mini decay curve sketch
        f'<line x1="20" y1="88" x2="206" y2="88" stroke="{MD["muted"]}" stroke-width="1.1" stroke-dasharray="3 3"/>'
        f'<path d="M24 48 L52 56 L80 72 L108 69 L136 74 L164 71 L192 80 L216 88" fill="none" stroke="{MD["orange"]}" stroke-width="2.4" stroke-linecap="round"/>'
        f'<circle cx="24" cy="48" r="3.5" fill="{MD["lime"]}"/><circle cx="216" cy="88" r="4" fill="{MD["orange"]}"/>'
        f'<text x="34" y="42" fill="{MD["lime"]}" font-size="13" class="np-hand">W9: +36.6%</text>'
        f'<text x="224" y="88" fill="{MD["orange"]}" font-size="14.5" class="np-hand">W16: −0.03%</text>'
        f'<text x="14" y="110" fill="{MD["cloud"]}" font-size="14.5" class="np-hand">Demand proven, habit refuted!</text>'
        f'</g>'
        f'</svg>'
    )
    _render_svg_card(svg, "Experiment Lab split-path diagram comparing free delivery versus ₹25 control routes and Week 9 to 16 decay")


def render_cities_illustration() -> None:
    """Section D: 4 distinctive city skylines, street grids, store-to-customer network sketches."""
    svg = (
        f'<svg viewBox="0 0 1120 148" xmlns="http://www.w3.org/2000/svg">'
        # Panel 1: Bengaluru (Tech skyline + dense green-lime web)
        f'<g transform="translate(20, 14)">'
        f'<rect x="0" y="0" width="256" height="120" rx="10" fill="{MD["navy"]}" stroke="{MD["lime"]}" stroke-width="1.5"/>'
        f'<path d="M18 82 L18 52 L34 52 L34 38 L52 38 L52 82 M58 82 L58 46 L76 46 L76 82" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.1"/>'
        f'<circle cx="96" cy="68" r="9" fill="{MD["teal"]}" opacity="0.45"/><line x1="96" y1="68" x2="96" y2="82" stroke="{MD["teal"]}" stroke-width="1.4"/>'
        f'<path d="M135 42 L185 32 L218 58 L165 72 Z" fill="none" stroke="{MD["lime"]}" stroke-width="1.4" class="np-route-flow"/>'
        f'<circle cx="135" cy="42" r="4" fill="{MD["lime"]}"/><circle cx="185" cy="32" r="4" fill="{MD["teal"]}"/><circle cx="218" cy="58" r="4" fill="{MD["lime"]}"/><circle cx="165" cy="72" r="4" fill="{MD["cloud"]}"/>'
        f'<text x="16" y="22" fill="{MD["lime"]}" font-size="11" font-weight="bold" class="np-mono-svg">#1 BENGALURU</text>'
        f'<text x="16" y="106" fill="{MD["cloud"]}" font-size="15" class="np-hand">44.9/night · Clears BE @ ₹25</text>'
        f'</g>'
        # Panel 2: Mumbai (Sea link arch + coastal skyline)
        f'<g transform="translate(294, 14)">'
        f'<rect x="0" y="0" width="256" height="120" rx="10" fill="{MD["navy"]}" stroke="{MD["teal"]}" stroke-width="1.5"/>'
        f'<path d="M14 82 Q 42 40, 74 82 M44 46 L44 82 M28 64 L44 46 L60 64" fill="none" stroke="{MD["teal"]}" stroke-width="1.5"/>'
        f'<rect x="82" y="34" width="20" height="48" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.1"/>'
        f'<rect x="106" y="48" width="18" height="34" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.1"/>'
        f'<path d="M145 44 L198 40 L216 68 L156 68 Z" fill="none" stroke="{MD["teal"]}" stroke-width="1.4" class="np-route-flow-slow"/>'
        f'<circle cx="145" cy="44" r="4" fill="{MD["teal"]}"/><circle cx="198" cy="40" r="4" fill="{MD["cloud"]}"/><circle cx="216" cy="68" r="4" fill="{MD["teal"]}"/>'
        f'<text x="16" y="22" fill="{MD["teal"]}" font-size="11" font-weight="bold" class="np-mono-svg">#2 MUMBAI</text>'
        f'<text x="16" y="106" fill="{MD["cloud"]}" font-size="15" class="np-hand">40.1/night · −₹3.71 from BE</text>'
        f'</g>'
        # Panel 3: Gurugram (Corporate glass towers + sparse grid)
        f'<g transform="translate(568, 14)">'
        f'<rect x="0" y="0" width="256" height="120" rx="10" fill="{MD["navy"]}" stroke="{MD["orange"]}" stroke-width="1.3"/>'
        f'<polygon points="20,82 32,34 46,34 52,82" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.1"/>'
        f'<rect x="58" y="42" width="22" height="40" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.1"/>'
        f'<line x1="136" y1="42" x2="210" y2="66" stroke="{MD["orange"]}" stroke-width="1.4" stroke-dasharray="3 5"/>'
        f'<circle cx="136" cy="42" r="3.8" fill="{MD["orange"]}"/><circle cx="210" cy="66" r="3.8" fill="{MD["muted"]}"/>'
        f'<text x="16" y="22" fill="{MD["orange"]}" font-size="11" font-weight="bold" class="np-mono-svg">#3 GURUGRAM</text>'
        f'<text x="16" y="106" fill="{MD["orange"]}" font-size="15" class="np-hand">23.4/night · Sparse grid (4→2)</text>'
        f'</g>'
        # Panel 4: Hyderabad (Charminar arches + alert tag)
        f'<g transform="translate(842, 14)">'
        f'<rect x="0" y="0" width="258" height="120" rx="10" fill="{MD["navy"]}" stroke="{MD["orange"]}" stroke-width="1.6"/>'
        f'<rect x="24" y="48" width="54" height="34" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.1"/>'
        f'<path d="M24 48 L24 32 M78 48 L78 32 M40 82 L40 62 A11 11 0 0 1 62 62 L62 82" fill="none" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<circle cx="24" cy="30" r="3" fill="{MD["orange"]}"/><circle cx="78" cy="30" r="3" fill="{MD["orange"]}"/>'
        f'<line x1="134" y1="52" x2="214" y2="52" stroke="{MD["orange"]}" stroke-width="1.4" stroke-dasharray="3 6"/>'
        f'<circle cx="134" cy="52" r="3.8" fill="{MD["orange"]}"/><circle cx="214" cy="52" r="3.8" fill="{MD["muted"]}"/>'
        f'<ellipse cx="174" cy="34" rx="46" ry="11" fill="none" stroke="{MD["orange"]}" stroke-width="1.3"/>'
        f'<text x="174" y="38" text-anchor="middle" fill="{MD["orange"]}" font-size="9" class="np-mono-svg">−₹54.67/ORD</text>'
        f'<text x="16" y="22" fill="{MD["orange"]}" font-size="11" font-weight="bold" class="np-mono-svg">#4 HYDERABAD</text>'
        f'<text x="16" y="106" fill="{MD["orange"]}" font-size="15" class="np-hand">22.6/night · ₹101.80 store cost</text>'
        f'</g>'
        f'</svg>'
    )
    _render_svg_card(svg, "Four-city urban skylines and dark-store route density sketches for Bengaluru, Mumbai, Gurugram, and Hyderabad")


def render_customers_illustration() -> None:
    """Section E: Ordering journey, repeat-order loops, shopping baskets, and cohort caveat."""
    svg = (
        f'<svg viewBox="0 0 1120 148" xmlns="http://www.w3.org/2000/svg">'
        f'<defs><marker id="arrowTealE" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L8 5 L0 9 z" fill="{MD["teal"]}"/></marker></defs>'
        # 1. Shopping Basket Doodle (Left)
        f'<g transform="translate(36, 22)">'
        f'<path d="M12 36 L82 36 L74 82 L20 82 Z" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.6" stroke-linejoin="round"/>'
        f'<path d="M26 36 L38 14 M68 36 L56 14" stroke="{MD["teal"]}" stroke-width="2" stroke-linecap="round"/>'
        f'<rect x="28" y="22" width="14" height="14" rx="2" fill="{MD["lime"]}" opacity="0.85"/>'
        f'<circle cx="56" cy="28" r="7" fill="{MD["orange"]}" opacity="0.85"/>'
        f'<line x1="28" y1="50" x2="66" y2="50" stroke="{MD["teal"]}" stroke-width="1.3"/><line x1="30" y1="62" x2="64" y2="62" stroke="{MD["teal"]}" stroke-width="1.3"/>'
        f'<text x="47" y="104" text-anchor="middle" fill="{MD["cloud"]}" font-size="9.5" class="np-mono-svg">8,968 NIGHT SHOPPERS</text>'
        f'</g>'
        # 2. Repeat-Order Orbit Loop (Center)
        f'<g transform="translate(220, 16)">'
        f'<rect x="0" y="34" width="136" height="50" rx="8" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'<text x="68" y="55" text-anchor="middle" fill="{MD["cloud"]}" font-size="10.5" font-weight="bold" class="np-mono-svg">1st NIGHT ORDER</text>'
        f'<text x="68" y="72" text-anchor="middle" fill="{MD["muted"]}" font-size="9.5" class="np-mono-svg">1,281 (1x only)</text>'
        f'<path d="M142 46 C 210 4, 290 4, 344 36" fill="none" stroke="{MD["teal"]}" stroke-width="2" class="np-route-flow" marker-end="url(#arrowTealE)"/>'
        f'<path d="M344 76 C 290 116, 210 116, 142 74" fill="none" stroke="{MD["lime"]}" stroke-width="2" class="np-route-flow-slow" marker-end="url(#arrowTealE)"/>'
        f'<ellipse cx="244" cy="58" rx="56" ry="18" fill="{MD["slate"]}" stroke="{MD["lime"]}" stroke-width="1.5"/>'
        f'<text x="244" y="62" text-anchor="middle" fill="{MD["lime"]}" font-size="12" font-weight="bold" class="np-mono-svg">85.72% REPEAT</text>'
        f'<rect x="352" y="34" width="144" height="50" rx="8" fill="{MD["navy"]}" stroke="{MD["teal"]}" stroke-width="1.6"/>'
        f'<text x="424" y="55" text-anchor="middle" fill="{MD["teal"]}" font-size="10.5" font-weight="bold" class="np-mono-svg">2+ REPEAT ORDERS</text>'
        f'<text x="424" y="72" text-anchor="middle" fill="{MD["lime"]}" font-size="9.5" class="np-mono-svg">7,687 loyal cohort</text>'
        f'</g>'
        # 3. Cohort Overlap + Descriptive Caveat Note (Right)
        f'<g transform="translate(756, 16)">'
        f'<rect x="0" y="0" width="336" height="116" rx="10" fill="{MD["slate"]}" stroke="{MD["orange"]}" stroke-width="1.4" stroke-dasharray="5 3"/>'
        f'<circle cx="48" cy="44" r="22" fill="none" stroke="{MD["teal"]}" stroke-width="1.6"/>'
        f'<circle cx="72" cy="44" r="22" fill="none" stroke="{MD["lime"]}" stroke-width="1.6"/>'
        f'<text x="60" y="48" text-anchor="middle" fill="{MD["cloud"]}" font-size="9" class="np-mono-svg">7,740</text>'
        f'<text x="112" y="36" fill="{MD["cloud"]}" font-size="10" class="np-mono-svg">86.3% shop BOTH Day &amp; Night</text>'
        f'<text x="112" y="53" fill="{MD["teal"]}" font-size="10" class="np-mono-svg">27% night adoption in 6+ day tier</text>'
        f'<text x="18" y="88" fill="{MD["orange"]}" font-size="16" class="np-hand">Note: 8-wk descriptive repeat ≠ causal habit!</text>'
        f'<line x1="18" y1="95" x2="310" y2="95" stroke="{MD["orange"]}" stroke-width="1.2" stroke-dasharray="3 2"/>'
        f'</g>'
        f'</svg>'
    )
    _render_svg_card(svg, "Customer behaviour journey showing grocery basket, 85.72% repeat-order cycle loop, and Day-Night cohort overlap")


def render_operations_illustration() -> None:
    """Section F: 24-hour dispatch clock, hourly rider surcharge, 15m vs 10m SLA stopwatches."""
    svg = (
        f'<svg viewBox="0 0 1120 144" xmlns="http://www.w3.org/2000/svg">'
        # 1. Midnight-to-4AM Demand Concentration Arc (Left)
        f'<g transform="translate(36, 16)">'
        f'<rect x="0" y="0" width="320" height="112" rx="10" fill="{MD["navy"]}" stroke="{MD["slate"]}" stroke-width="1.4"/>'
        f'<text x="16" y="22" fill="{MD["teal"]}" font-size="9.5" class="np-mono-svg">NIGHT DEMAND CONCENTRATION</text>'
        f'<rect x="16" y="34" width="118" height="24" rx="4" fill="{MD["teal"]}" opacity="0.9"/>'
        f'<rect x="138" y="34" width="84" height="24" rx="4" fill="{MD["teal"]}" opacity="0.6"/>'
        f'<rect x="226" y="34" width="50" height="24" rx="4" fill="{MD["lime"]}" opacity="0.65"/>'
        f'<rect x="280" y="34" width="26" height="24" rx="4" fill="{MD["orange"]}"/>'
        f'<text x="75" y="50" text-anchor="middle" fill="{MD["navy"]}" font-size="9" font-weight="bold" class="np-mono-svg">00h: 41.9%</text>'
        f'<text x="180" y="50" text-anchor="middle" fill="{MD["navy"]}" font-size="9" font-weight="bold" class="np-mono-svg">01h: 30.0%</text>'
        f'<text x="293" y="50" text-anchor="middle" fill="{MD["navy"]}" font-size="8" font-weight="bold" class="np-mono-svg">03h</text>'
        f'<text x="16" y="84" fill="{MD["lime"]}" font-size="16" class="np-hand">71.8% arrive 00:00–01:59 IST</text>'
        f'<text x="16" y="102" fill="{MD["orange"]}" font-size="10" class="np-mono-svg">03:00–04:00: 10.1% orders, 3.26% refund peak</text>'
        f'</g>'
        # 2. SLA Stopwatch Comparison (Center)
        f'<g transform="translate(384, 16)">'
        f'<rect x="0" y="0" width="352" height="112" rx="10" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<circle cx="56" cy="56" r="30" fill="{MD["navy"]}" stroke="{MD["teal"]}" stroke-width="2"/>'
        f'<text x="56" y="53" text-anchor="middle" fill="{MD["teal"]}" font-size="11" font-weight="bold" class="np-mono-svg">15m</text>'
        f'<text x="56" y="67" text-anchor="middle" fill="{MD["muted"]}" font-size="8" class="np-mono-svg">NIGHT SLA</text>'
        f'<text x="108" y="60" fill="{MD["cloud"]}" font-size="14" class="np-mono-svg">vs</text>'
        f'<circle cx="154" cy="56" r="30" fill="{MD["navy"]}" stroke="{MD["lime"]}" stroke-width="2"/>'
        f'<text x="154" y="53" text-anchor="middle" fill="{MD["lime"]}" font-size="11" font-weight="bold" class="np-mono-svg">10m</text>'
        f'<text x="154" y="67" text-anchor="middle" fill="{MD["muted"]}" font-size="8" class="np-mono-svg">DAY SLA</text>'
        f'<text x="200" y="34" fill="{MD["cloud"]}" font-size="9.5" class="np-mono-svg">THE SLA ILLUSION</text>'
        f'<text x="200" y="54" fill="{MD["lime"]}" font-size="10.5" class="np-mono-svg">Actual: 12.51m vs 9.12m</text>'
        f'<text x="200" y="76" fill="{MD["orange"]}" font-size="15" class="np-hand">Only 28.35% night ≤10m!</text>'
        f'<text x="200" y="96" fill="{MD["muted"]}" font-size="8.5" class="np-mono-svg">5m wider SLA drives 80.3% OTD</text>'
        f'</g>'
        # 3. Refund Defect Crate (Right)
        f'<g transform="translate(764, 16)">'
        f'<rect x="0" y="0" width="326" height="112" rx="10" fill="{MD["navy"]}" stroke="{MD["orange"]}" stroke-width="1.4"/>'
        f'<rect x="20" y="28" width="44" height="44" rx="4" fill="{MD["slate"]}" stroke="{MD["orange"]}" stroke-width="1.6"/>'
        f'<path d="M32 40 L52 60 M52 40 L32 60" stroke="{MD["orange"]}" stroke-width="2.2" stroke-linecap="round"/>'
        f'<text x="78" y="36" fill="{MD["orange"]}" font-size="10.5" font-weight="bold" class="np-mono-svg">4.62% NIGHT REFUND RATE</text>'
        f'<text x="78" y="54" fill="{MD["cloud"]}" font-size="9.5" class="np-mono-svg">On-time: 4.68% | Late: 4.40%</text>'
        f'<text x="78" y="80" fill="{MD["lime"]}" font-size="16" class="np-hand">Pick/cold-chain defects, not speed!</text>'
        f'<text x="78" y="98" fill="{MD["muted"]}" font-size="8.5" class="np-mono-svg">HIGHEST: SHYD03 (3.35%) · SGUR03 (3.08%)</text>'
        f'</g>'
        f'</svg>'
    )
    _render_svg_card(svg, "Operations intelligence diagram showing 00:00-01:59 demand peak, 15m vs 10m SLA stopwatches, and picking defect refunds")


def render_simulator_illustration() -> None:
    """Section G: Delivery rider & city night, lever arrows, break-even scale, demand vs cost."""
    svg = (
        f'<svg viewBox="0 0 1120 150" xmlns="http://www.w3.org/2000/svg">'
        f'<defs><marker id="arrowLimeG" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L8 5 L0 9 z" fill="{MD["lime"]}"/></marker></defs>'
        # 1. Night Rider & Streetlamp Scene (Left)
        f'<g transform="translate(24, 18)">'
        f'<rect x="0" y="0" width="248" height="114" rx="10" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<text x="14" y="18" fill="{MD["teal"]}" font-size="9" class="np-mono-svg">NIGHTSHIFT SCENARIO ENGINE</text>'
        f'<path d="M22 92 L22 36 L34 36" fill="none" stroke="{MD["muted"]}" stroke-width="2"/>'
        f'<polygon points="34,36 16,92 52,92" fill="{MD["lime"]}" opacity="0.12"/>'
        f'<path d="M16 92 L232 92" stroke="{MD["teal"]}" stroke-width="2" class="np-route-flow"/>'
        f'<g transform="translate(94, 48)"><g class="np-scooter-bob">'
        f'<circle cx="12" cy="34" r="7" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.8"/>'
        f'<circle cx="46" cy="34" r="7" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.8"/>'
        f'<path d="M12 34 L22 23 L38 23 L46 34 M38 23 L35 12 L42 10" fill="none" stroke="{MD["orange"]}" stroke-width="2.2" stroke-linecap="round"/>'
        f'<rect x="4" y="13" width="14" height="10" rx="2" fill="{MD["teal"]}" stroke="{MD["cloud"]}" stroke-width="1.2"/>'
        f'<polygon points="45,11 72,5 72,18" fill="{MD["lime"]}" opacity="0.25"/>'
        f'</g></g>'
        f'<text x="124" y="108" text-anchor="middle" fill="{MD["cloud"]}" font-size="13.5" class="np-hand">Adjust unit-economics levers</text>'
        f'</g>'
        # 2. Scenario Adjustment Levers (Center)
        f'<g transform="translate(298, 18)">'
        f'<rect x="0" y="0" width="386" height="114" rx="10" fill="{MD["navy"]}" stroke="{MD["teal"]}" stroke-width="1.4"/>'
        f'<text x="18" y="22" fill="{MD["lime"]}" font-size="9.5" class="np-mono-svg">SIMULATION LEVERS → BREAK-EVEN SHIFT</text>'
        # Slider icon doodles
        f'<line x1="20" y1="44" x2="150" y2="44" stroke="{MD["slate"]}" stroke-width="4" stroke-linecap="round"/>'
        f'<circle cx="116" cy="44" r="6" fill="{MD["lime"]}"/><text x="164" y="48" fill="{MD["cloud"]}" font-size="10" class="np-mono-svg">Delivery Fee: ₹0 → ₹25 ↑</text>'
        f'<line x1="20" y1="68" x2="150" y2="68" stroke="{MD["slate"]}" stroke-width="4" stroke-linecap="round"/>'
        f'<circle cx="72" cy="68" r="6" fill="{MD["teal"]}"/><text x="164" y="72" fill="{MD["cloud"]}" font-size="10" class="np-mono-svg">Hub Stores: 4 → 2 / city ↓</text>'
        f'<line x1="20" y1="92" x2="150" y2="92" stroke="{MD["slate"]}" stroke-width="4" stroke-linecap="round"/>'
        f'<circle cx="62" cy="92" r="6" fill="{MD["orange"]}"/><text x="164" y="96" fill="{MD["cloud"]}" font-size="10" class="np-mono-svg">Refunds: 2.72% → 1.81% ↓</text>'
        f'</g>'
        f'<path d="M692 75 L724 75" fill="none" stroke="{MD["lime"]}" stroke-width="2" marker-end="url(#arrowLimeG)"/>'
        # 3. Break-Even Balance Scale & Sensitivity Badge (Right)
        f'<g transform="translate(734, 18)">'
        f'<rect x="0" y="0" width="360" height="114" rx="10" fill="{MD["slate"]}" stroke="{MD["lime"]}" stroke-width="1.5"/>'
        # Balance scale sketch
        f'<line x1="58" y1="84" x2="58" y2="34" stroke="{MD["cloud"]}" stroke-width="2"/>'
        f'<line x1="36" y1="84" x2="80" y2="84" stroke="{MD["cloud"]}" stroke-width="2"/>'
        f'<line x1="22" y1="42" x2="94" y2="28" stroke="{MD["lime"]}" stroke-width="2.2"/>'
        f'<path d="M14 44 L30 44 L22 58 Z" fill="{MD["orange"]}"/><path d="M86 30 L102 30 L94 44 Z" fill="{MD["lime"]}"/>'
        f'<text x="116" y="34" fill="{MD["orange"]}" font-size="10" class="np-mono-svg">Baseline: −₹714,893 (50.1/nt BE)</text>'
        f'<text x="116" y="58" fill="{MD["lime"]}" font-size="11" font-weight="bold" class="np-mono-svg">Upside:   +₹591,954 (38.9/nt BE)</text>'
        f'<text x="116" y="88" fill="{MD["cloud"]}" font-size="15" class="np-hand">Deterministic sensitivity — not forecast</text>'
        f'<line x1="116" y1="94" x2="338" y2="94" stroke="{MD["lime"]}" stroke-width="1.2" stroke-dasharray="3 2"/>'
        f'</g>'
        f'</svg>'
    )
    _render_svg_card(svg, "NightShift Simulator illustration with night scooter, lever sliders, and break-even balance scale")


def render_evidence_illustration() -> None:
    """Section H: Documents, spreadsheets, receipts, magnifying glass over figures, audit stamps."""
    svg = (
        f'<svg viewBox="0 0 1120 148" xmlns="http://www.w3.org/2000/svg">'
        # 1. Ledger Spreadsheet & SQL Sheet (Left)
        f'<g transform="translate(30, 16)">'
        f'<rect x="0" y="6" width="210" height="104" rx="6" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'<rect x="0" y="6" width="210" height="20" rx="6" fill="{MD["navy"]}" stroke="{MD["teal"]}" stroke-width="1.1"/>'
        f'<text x="12" y="19" fill="{MD["teal"]}" font-size="9" class="np-mono-svg">DUCKDB AUDIT · 01_CLEAN_PIPELINE.SQL</text>'
        f'<line x1="12" y1="42" x2="196" y2="42" stroke="{MD["muted"]}" stroke-width="0.9"/><line x1="12" y1="60" x2="196" y2="60" stroke="{MD["muted"]}" stroke-width="0.9"/><line x1="12" y1="78" x2="196" y2="78" stroke="{MD["muted"]}" stroke-width="0.9"/>'
        f'<line x1="88" y1="28" x2="88" y2="100" stroke="{MD["muted"]}" stroke-width="0.9"/><line x1="148" y1="28" x2="148" y2="100" stroke="{MD["muted"]}" stroke-width="0.9"/>'
        f'<text x="16" y="38" fill="{MD["cloud"]}" font-size="8.5" class="np-mono-svg">RAW ROWS</text><text x="96" y="38" fill="{MD["cloud"]}" font-size="8.5" class="np-mono-svg">340,249</text>'
        f'<text x="16" y="55" fill="{MD["orange"]}" font-size="8.5" class="np-mono-svg">DUPS DROPPED</text><text x="96" y="55" fill="{MD["orange"]}" font-size="8.5" class="np-mono-svg">−3,702</text>'
        f'<text x="16" y="73" fill="{MD["teal"]}" font-size="8.5" class="np-mono-svg">UTC→IST FIX</text><text x="96" y="73" fill="{MD["teal"]}" font-size="8.5" class="np-mono-svg">102,224</text>'
        f'<text x="16" y="94" fill="{MD["lime"]}" font-size="8.5" font-weight="bold" class="np-mono-svg">CLEAN DELIV.</text><text x="96" y="94" fill="{MD["lime"]}" font-size="8.5" font-weight="bold" class="np-mono-svg">316,981</text>'
        f'</g>'
        # 2. Refund Receipt + Magnifying Glass Inspecting Figures (Center)
        f'<g transform="translate(274, 14)">'
        f'<path d="M0 10 L186 10 L186 112 L174 106 L162 112 L150 106 L138 112 L126 106 L114 112 L102 106 L90 112 L78 106 L66 112 L54 106 L42 112 L30 106 L18 112 L6 106 L0 112 Z" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<text x="14" y="30" fill="{MD["orange"]}" font-size="9" class="np-mono-svg">O0306630-R  −₹369.65</text>'
        f'<text x="14" y="47" fill="{MD["cloud"]}" font-size="8.5" class="np-mono-svg">Lag vs parent: +6:00:00</text>'
        f'<text x="14" y="64" fill="{MD["teal"]}" font-size="8.5" class="np-mono-svg">Linked by order_id ✓</text>'
        f'<text x="14" y="84" fill="{MD["lime"]}" font-size="8.5" class="np-mono-svg">4,303 boundary fixes</text>'
        # Magnifying glass
        f'<circle cx="152" cy="56" r="28" fill="rgba(66, 198, 181, 0.14)" stroke="{MD["teal"]}" stroke-width="3"/>'
        f'<path d="M138 44 A18 18 0 0 1 162 40" fill="none" stroke="{MD["cloud"]}" stroke-width="1.5" stroke-linecap="round"/>'
        f'<line x1="172" y1="76" x2="198" y2="104" stroke="{MD["orange"]}" stroke-width="5" stroke-linecap="round"/>'
        f'</g>'
        # 3. Verified Governance Badges & Evidence Stamps (Right)
        f'<g transform="translate(508, 16)">'
        f'<rect x="0" y="0" width="582" height="116" rx="10" fill="{MD["slate"]}" stroke="{MD["teal"]}" stroke-width="1.3"/>'
        # Stamp 1
        f'<rect x="18" y="16" width="168" height="84" rx="8" fill="{MD["navy"]}" stroke="{MD["lime"]}" stroke-width="1.3"/>'
        f'<text x="102" y="38" text-anchor="middle" fill="{MD["lime"]}" font-size="11" font-weight="bold" class="np-mono-svg">0 CONFLICTS</text>'
        f'<text x="102" y="56" text-anchor="middle" fill="{MD["cloud"]}" font-size="9" class="np-mono-svg">Across 3,702 dup pairs</text>'
        f'<text x="102" y="82" text-anchor="middle" fill="{MD["lime"]}" font-size="15" class="np-hand">App + LegacyPOS synced ✓</text>'
        # Stamp 2
        f'<rect x="206" y="16" width="168" height="84" rx="8" fill="{MD["navy"]}" stroke="{MD["teal"]}" stroke-width="1.3"/>'
        f'<text x="290" y="38" text-anchor="middle" fill="{MD["teal"]}" font-size="11" font-weight="bold" class="np-mono-svg">896 STORE-NIGHTS</text>'
        f'<text x="290" y="56" text-anchor="middle" fill="{MD["cloud"]}" font-size="9" class="np-mono-svg">16 stores × 56 nights</text>'
        f'<text x="290" y="82" text-anchor="middle" fill="{MD["teal"]}" font-size="15" class="np-hand">0-order guard active ✓</text>'
        # Stamp 3
        f'<rect x="394" y="16" width="168" height="84" rx="8" fill="{MD["navy"]}" stroke="{MD["orange"]}" stroke-width="1.3"/>'
        f'<text x="478" y="38" text-anchor="middle" fill="{MD["orange"]}" font-size="11" font-weight="bold" class="np-mono-svg">12 SQL QUERIES</text>'
        f'<text x="478" y="56" text-anchor="middle" fill="{MD["cloud"]}" font-size="9" class="np-mono-svg">100% SQL-to-Python parity</text>'
        f'<text x="478" y="82" text-anchor="middle" fill="{MD["orange"]}" font-size="15" class="np-hand">No double-counting ✓</text>'
        f'</g>'
        f'</svg>'
    )
    _render_svg_card(svg, "Evidence Desk audit workbench with SQL ledger, refund receipt under magnifying glass, and verification stamps")


def render_assistant_illustration() -> None:
    """Section I: Research notebook, connected evidence tools, citations & abstention gate (NO robots/chatbots)."""
    svg = (
        f'<svg viewBox="0 0 1120 148" xmlns="http://www.w3.org/2000/svg">'
        f'<defs>'
        f'<marker id="arrowTealI" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L8 5 L0 9 z" fill="{MD["teal"]}"/></marker>'
        f'<marker id="arrowLimeI" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L8 5 L0 9 z" fill="{MD["lime"]}"/></marker>'
        f'</defs>'
        # 1. Spiral Research Notebook + Highlighter Stroke (Left)
        f'<g transform="translate(28, 16)">'
        f'<rect x="10" y="0" width="194" height="114" rx="8" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'<circle cx="10" cy="20" r="4" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<circle cx="10" cy="40" r="4" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<circle cx="10" cy="60" r="4" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<circle cx="10" cy="80" r="4" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<circle cx="10" cy="100" r="4" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<text x="26" y="22" fill="{MD["teal"]}" font-size="9.5" class="np-mono-svg">ANALYST RESEARCH BRIEF</text>'
        f'<rect x="26" y="34" width="154" height="12" rx="2" fill="{MD["lime"]}" opacity="0.25"/>'
        f'<text x="28" y="43" fill="{MD["lime"]}" font-size="9" class="np-mono-svg">No invented numbers rule</text>'
        f'<line x1="26" y1="60" x2="180" y2="60" stroke="{MD["muted"]}" stroke-width="1.1"/>'
        f'<line x1="26" y1="74" x2="164" y2="74" stroke="{MD["muted"]}" stroke-width="1.1"/>'
        f'<text x="26" y="98" fill="{MD["cloud"]}" font-size="15" class="np-hand">Every figure traced to DuckDB</text>'
        f'</g>'
        # 2. Connected Grounded Tool Nodes (Center)
        f'<path d="M236 73 L282 40" fill="none" stroke="{MD["teal"]}" stroke-width="1.7" class="np-route-flow" marker-end="url(#arrowTealI)"/>'
        f'<path d="M236 73 L282 74" fill="none" stroke="{MD["lime"]}" stroke-width="1.7" marker-end="url(#arrowLimeI)"/>'
        f'<path d="M236 73 L282 106" fill="none" stroke="{MD["teal"]}" stroke-width="1.7" class="np-route-flow" marker-end="url(#arrowTealI)"/>'
        f'<g transform="translate(292, 16)">'
        f'<rect x="0" y="2" width="184" height="32" rx="6" fill="{MD["navy"]}" stroke="{MD["teal"]}" stroke-width="1.3"/>'
        f'<text x="92" y="22" text-anchor="middle" fill="{MD["cloud"]}" font-size="9.5" class="np-mono-svg">get_metric() · compare_city()</text>'
        f'<rect x="0" y="41" width="184" height="32" rx="6" fill="{MD["navy"]}" stroke="{MD["lime"]}" stroke-width="1.3"/>'
        f'<text x="92" y="61" text-anchor="middle" fill="{MD["lime"]}" font-size="9.5" class="np-mono-svg">get_experiment() · get_cost()</text>'
        f'<rect x="0" y="80" width="184" height="32" rx="6" fill="{MD["navy"]}" stroke="{MD["teal"]}" stroke-width="1.3"/>'
        f'<text x="92" y="100" text-anchor="middle" fill="{MD["cloud"]}" font-size="9.5" class="np-mono-svg">run_scenario() · summary()</text>'
        f'</g>'
        f'<path d="M484 74 L538 74" fill="none" stroke="{MD["lime"]}" stroke-width="2" marker-end="url(#arrowLimeI)"/>'
        # 3. Citation Card & Abstention Guardrail (Right)
        f'<g transform="translate(548, 16)">'
        f'<rect x="0" y="0" width="268" height="114" rx="10" fill="{MD["navy"]}" stroke="{MD["lime"]}" stroke-width="1.4"/>'
        f'<text x="16" y="22" fill="{MD["lime"]}" font-size="9.5" font-weight="bold" class="np-mono-svg">MANDATORY 5-PART CITATION</text>'
        f'<text x="16" y="42" fill="{MD["cloud"]}" font-size="9.5" class="np-mono-svg">• Metric &amp; Value   • Period (8w / 16w)</text>'
        f'<text x="16" y="60" fill="{MD["cloud"]}" font-size="9.5" class="np-mono-svg">• Population       • DuckDB Source</text>'
        f'<text x="16" y="78" fill="{MD["teal"]}" font-size="9.5" class="np-mono-svg">• Explicit Caveat &amp; Causal Scope</text>'
        f'<text x="16" y="101" fill="{MD["lime"]}" font-size="15" class="np-hand">42/42 Eval Suite Verified ✓</text>'
        f'</g>'
        f'<g transform="translate(836, 16)">'
        f'<rect x="0" y="0" width="254" height="114" rx="10" fill="{MD["slate"]}" stroke="{MD["orange"]}" stroke-width="1.5" stroke-dasharray="5 3"/>'
        f'<path d="M26 24 L42 18 L58 24 L58 42 C58 53, 42 60, 42 60 C42 60, 26 53, 26 42 Z" fill="{MD["navy"]}" stroke="{MD["orange"]}" stroke-width="1.6"/>'
        f'<line x1="34" y1="32" x2="50" y2="48" stroke="{MD["orange"]}" stroke-width="2" stroke-linecap="round"/>'
        f'<text x="72" y="34" fill="{MD["orange"]}" font-size="10" font-weight="bold" class="np-mono-svg">ABSTENTION GUARDRAIL</text>'
        f'<text x="72" y="52" fill="{MD["cloud"]}" font-size="9" class="np-mono-svg">Refuses SKUs, weather,</text>'
        f'<text x="72" y="66" fill="{MD["cloud"]}" font-size="9" class="np-mono-svg">competitors &amp; 2027 forecasts</text>'
        f'<text x="20" y="96" fill="{MD["orange"]}" font-size="15" class="np-hand">Never hallucinates missing columns</text>'
        f'</g>'
        f'</svg>'
    )
    _render_svg_card(svg, "Research notebook and connected analytical tool pipeline with mandatory citations and abstention guardrail")

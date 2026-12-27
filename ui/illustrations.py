"""Midnight Purple editorial SVG illustrations, hand-drawn doodles, and animated storytelling scenes."""

from __future__ import annotations

import streamlit as st

MD = {
    "navy": "#150F26",      # Deep dark-purple surface
    "slate": "#1D1535",     # Elevated violet card
    "border": "#312554",    # Muted twilight purple border
    "blue": "#A78BFA",      # Lavender-violet primary accent
    "orange": "#FF754A",    # Coral-orange alert/loss accent
    "lime": "#D6F36A",      # Electric lime highlight
    "teal": "#2DD4BF",      # Delivery teal accent
    "cloud": "#F4F0FA",     # Crisp warm lavender-white
    "muted": "#BDB2D6",     # Soft lavender-gray secondary text
    "red": "#FB7185",
    "green": "#34D399",
}


def _render_svg_card(svg_markup: str, aria_label: str, card_cls: str = "np-illo-card") -> None:
    """Render a compact single-line inline SVG via st.markdown (preserves SVG DOM via rehype-raw)."""
    clean_svg = " ".join(svg_markup.splitlines()).strip()
    st.markdown(
        f'<div class="{card_cls}" role="img" aria-label="{aria_label}">{clean_svg}</div>',
        unsafe_allow_html=True,
    )


def render_sidebar_dispatch_doodle() -> None:
    """Animated Midnight Dispatch scooter & 00:00-04:00 badge for the sidebar."""
    svg = (
        f'<svg viewBox="0 0 240 44" xmlns="http://www.w3.org/2000/svg">'
        f'<rect x="1" y="1" width="238" height="42" rx="8" fill="{MD["navy"]}" stroke="{MD["border"]}" stroke-width="1"/>'
        f'<path d="M12 34 Q 80 28, 145 33 T 228 31" fill="none" stroke="{MD["teal"]}" stroke-width="1.6" class="np-route-flow-fast"/>'
        f'<path d="M26 11 A7 7 0 1 0 34 20 A5.5 5.5 0 1 1 26 11 Z" fill="{MD["lime"]}" opacity="0.95"/>'
        f'<circle cx="44" cy="12" r="1.3" fill="{MD["cloud"]}" class="np-beacon-pulse"/>'
        f'<circle cx="56" cy="16" r="1.2" fill="{MD["blue"]}" class="np-beacon-pulse-alt"/>'
        f'<circle cx="70" cy="11" r="1.1" fill="{MD["teal"]}" class="np-beacon-pulse"/>'
        # Outer coordinate translate, middle cruise, inner bob (never mixing SVG transform & CSS transform)
        f'<g transform="translate(76, 11)"><g class="np-scooter-cruise"><g class="np-scooter-bob">'
        f'<circle cx="6" cy="18" r="4.2" fill="none" stroke="{MD["cloud"]}" stroke-width="1.6"/>'
        f'<circle cx="24" cy="18" r="4.2" fill="none" stroke="{MD["cloud"]}" stroke-width="1.6"/>'
        f'<path d="M6 18 L12 12 L21 12 L24 18 M19 12 L17 5 L22 5" fill="none" stroke="{MD["orange"]}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<rect x="2" y="6" width="8" height="6" rx="1.2" fill="{MD["teal"]}" stroke="{MD["navy"]}" stroke-width="0.8"/>'
        f'<path d="M27 11 L37 9 L27 14 Z" fill="{MD["lime"]}" opacity="0.38" class="np-beacon-pulse"/>'
        f'</g></g></g>'
        f'<rect x="148" y="9" width="80" height="20" rx="5" fill="{MD["slate"]}" stroke="{MD["blue"]}" stroke-width="1"/>'
        f'<text x="188" y="22.5" text-anchor="middle" fill="{MD["cloud"]}" font-size="10" class="np-mono-svg">00:00–04:00</text>'
        f'</svg>'
    )
    clean_svg = " ".join(svg.splitlines()).strip()
    st.markdown(f'<div class="np-sidebar-illo">{clean_svg}</div>', unsafe_allow_html=True)


def render_pulse_illustration() -> None:
    """Signature Animated Hero: Isometric dark-store dispatch cruising into the ₹2,300 store-night fulcrum."""
    svg = (
        f'<svg viewBox="0 0 1120 174" xmlns="http://www.w3.org/2000/svg">'
        f'<defs>'
        f'<marker id="arrowOrangeA" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
        f'<path d="M 0 1 L 8 5 L 0 9 z" fill="{MD["orange"]}"/></marker>'
        f'<marker id="arrowTealA" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
        f'<path d="M 0 1 L 8 5 L 0 9 z" fill="{MD["teal"]}"/></marker>'
        f'</defs>'
        # Night skyline backdrop & twinkling stars
        f'<line x1="20" y1="150" x2="1100" y2="150" stroke="{MD["border"]}" stroke-width="1"/>'
        f'<path d="M42 22 A11 11 0 1 0 55 35 A8.5 8.5 0 1 1 42 22 Z" fill="{MD["lime"]}"/>'
        f'<circle cx="94" cy="24" r="1.6" fill="{MD["cloud"]}" class="np-beacon-pulse"/>'
        f'<circle cx="195" cy="18" r="1.6" fill="{MD["blue"]}" class="np-beacon-pulse-alt"/>'
        f'<circle cx="385" cy="22" r="1.5" fill="{MD["teal"]}" class="np-beacon-pulse"/>'
        f'<circle cx="555" cy="16" r="1.7" fill="{MD["lime"]}" class="np-beacon-pulse-alt"/>'
        f'<circle cx="885" cy="20" r="1.6" fill="{MD["blue"]}" class="np-beacon-pulse"/>'
        # LEFT: Isometric Dark-Store Hub + Animated Scooter & Parcel Dispatch
        f'<g transform="translate(32, 46)">'
        f'<polygon points="18,46 66,24 114,46 66,68" fill="{MD["slate"]}" stroke="{MD["teal"]}" stroke-width="1.5"/>'
        f'<polygon points="18,46 66,68 66,102 18,80" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'<polygon points="114,46 66,68 66,102 114,80" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'<polygon points="28,58 54,70 54,90 28,78" fill="{MD["navy"]}" stroke="{MD["lime"]}" stroke-width="1.2"/>'
        f'<circle cx="66" cy="20" r="3" fill="{MD["lime"]}" class="np-node-pop"/>'
        f'<text x="66" y="13" text-anchor="middle" fill="{MD["teal"]}" font-size="9" class="np-mono-svg">16 NIGHT HUBS · 00–04 IST</text>'
        f'<text x="66" y="114" text-anchor="middle" fill="{MD["cloud"]}" font-size="14" class="np-hand">Growth: +14.85% RCT lift</text>'
        f'</g>'
        # Floating Grocery Crates
        f'<g transform="translate(174, 78)"><g class="np-parcel-float">'
        f'<polygon points="14,14 32,5 50,14 32,23" fill="{MD["teal"]}" opacity="0.35" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<polygon points="14,14 32,23 32,42 14,33" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<polygon points="50,14 32,23 32,42 50,33" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<path d="M5 38 L-10 38 L-6 12 L10 12 Z" fill="{MD["navy"]}" stroke="{MD["lime"]}" stroke-width="1.3"/>'
        f'</g></g>'
        # Curved Night Dispatch Highway
        f'<path d="M148 138 Q 275 122, 412 130" fill="none" stroke="{MD["border"]}" stroke-width="10" stroke-linecap="round"/>'
        f'<path d="M148 138 Q 275 122, 412 130" fill="none" stroke="{MD["teal"]}" stroke-width="2" class="np-route-flow-fast" marker-end="url(#arrowTealA)"/>'
        # Cruising & bobbing Scooter Rider
        f'<g transform="translate(232, 86)"><g class="np-scooter-cruise"><g class="np-scooter-bob">'
        f'<circle cx="14" cy="40" r="8" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="2"/>'
        f'<circle cx="52" cy="40" r="8" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="2"/>'
        f'<path d="M14 40 L24 28 L42 28 L52 40 M42 28 L38 14 L46 12" fill="none" stroke="{MD["orange"]}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<rect x="4" y="15" width="17" height="14" rx="2" fill="{MD["teal"]}" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<circle cx="31" cy="11" r="4.5" fill="{MD["cloud"]}" stroke="{MD["orange"]}" stroke-width="1.5"/>'
        f'<polygon points="50,15 84,5 84,25" fill="{MD["lime"]}" opacity="0.28" class="np-beacon-pulse"/>'
        f'</g></g></g>'
        # CENTER: Signature Metaphor — Ticking Clock & Rocking Break-Even Fulcrum
        f'<g transform="translate(432, 16)">'
        f'<rect x="0" y="0" width="270" height="142" rx="12" fill="{MD["slate"]}" stroke="{MD["blue"]}" stroke-width="1.4"/>'
        f'<text x="135" y="19" text-anchor="middle" fill="{MD["blue"]}" font-size="9" class="np-mono-svg">THE CENTRAL DISPATCH EQUATION</text>'
        # Animated Midnight Dial
        f'<circle cx="52" cy="64" r="24" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.5"/>'
        f'<path d="M52 40 A24 24 0 0 1 73 76" fill="none" stroke="{MD["orange"]}" stroke-width="4" stroke-linecap="round"/>'
        f'<line x1="52" y1="64" x2="64" y2="69" stroke="{MD["cloud"]}" stroke-width="1.6" stroke-linecap="round"/>'
        f'<line x1="52" y1="64" x2="52" y2="46" stroke="{MD["lime"]}" stroke-width="2" stroke-linecap="round" class="np-clock-sweep"/>'
        f'<circle cx="52" cy="64" r="2.2" fill="{MD["orange"]}"/>'
        f'<text x="52" y="102" text-anchor="middle" fill="{MD["lime"]}" font-size="8.5" class="np-mono-svg">00:00–04:00</text>'
        # Rocking Break-Even Seesaw
        f'<polygon points="168,108 178,90 188,108" fill="{MD["cloud"]}"/>'
        f'<g transform="translate(178, 90)"><g class="np-seesaw-tilt">'
        f'<line x1="-66" y1="0" x2="68" y2="0" stroke="{MD["lime"]}" stroke-width="2.4" stroke-linecap="round"/>'
        f'<rect x="-64" y="-22" width="44" height="18" rx="3" fill="{MD["teal"]}"/><text x="-42" y="-10" text-anchor="middle" fill="{MD["navy"]}" font-size="8" font-weight="bold" class="np-mono-svg">+₹45.9 VAR</text>'
        f'<rect x="14" y="-24" width="54" height="20" rx="3" fill="{MD["orange"]}"/><text x="41" y="-11" text-anchor="middle" fill="{MD["navy"]}" font-size="8" font-weight="bold" class="np-mono-svg">−₹70.2 RENT</text>'
        f'</g></g>'
        f'<text x="135" y="128" text-anchor="middle" fill="{MD["cloud"]}" font-size="14" class="np-hand">32.8/nt actual vs 38.9 BE @ ₹25 fee</text>'
        f'</g>'
        # RIGHT: City Skyline Verdict & Animated Hand-Drawn CFO Finding
        f'<g transform="translate(724, 24)">'
        f'<rect x="0" y="34" width="38" height="68" fill="{MD["slate"]}" stroke="{MD["muted"]}" stroke-width="1.1"/>'
        f'<rect x="42" y="18" width="46" height="84" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<rect x="92" y="38" width="38" height="64" fill="{MD["slate"]}" stroke="{MD["muted"]}" stroke-width="1.1"/>'
        f'<rect x="134" y="24" width="48" height="78" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<rect x="10" y="46" width="7" height="8" fill="{MD["lime"]}" class="np-beacon-pulse"/>'
        f'<rect x="52" y="30" width="9" height="9" fill="{MD["lime"]}" class="np-beacon-pulse-alt"/>'
        f'<rect x="70" y="48" width="9" height="9" fill="{MD["orange"]}" class="np-beacon-pulse"/>'
        f'<rect x="144" y="36" width="9" height="9" fill="{MD["teal"]}" class="np-beacon-pulse-alt"/>'
        f'<rect x="164" y="54" width="9" height="9" fill="{MD["lime"]}" class="np-beacon-pulse"/>'
        f'<text x="90" y="120" text-anchor="middle" fill="{MD["green"]}" font-size="13.5" class="np-hand">BLR clears BE @ ₹25!</text>'
        f'</g>'
        # Circled CFO Finding & Draw-in Animation
        f'<g transform="translate(918, 20)">'
        f'<text x="86" y="22" text-anchor="middle" fill="{MD["teal"]}" font-size="16" class="np-hand">Night Share: 16.89%</text>'
        f'<line x1="20" y1="27" x2="152" y2="27" stroke="{MD["teal"]}" stroke-width="1.5" class="np-line-draw"/>'
        f'<ellipse cx="86" cy="64" rx="84" ry="20" fill="none" stroke="{MD["orange"]}" stroke-width="1.9" class="np-circle-draw" transform="rotate(-1.5 86 64)"/>'
        f'<text x="86" y="69" text-anchor="middle" fill="{MD["orange"]}" font-size="16.5" class="np-hand">CFO: −₹24.36/ord CM</text>'
        f'<path d="M12 96 Q 48 112, 86 106" fill="none" stroke="{MD["lime"]}" stroke-width="1.5" class="np-route-flow" marker-end="url(#arrowTealA)"/>'
        f'<text x="86" y="125" text-anchor="middle" fill="{MD["lime"]}" font-size="14" class="np-hand">Reprice + Consolidate, not exit</text>'
        f'</g>'
        f'</svg>'
    )
    _render_svg_card(svg, "Animated Midnight Dispatch scene contrasting +14.85% night demand against the ₹2,300/store-night fixed-cost fulcrum")


def render_economics_illustration() -> None:
    """Section B: Animated cost-flow receipt sketches, rider/packaging/store doodles, P&L ledger callouts."""
    svg = (
        f'<svg viewBox="0 0 1120 148" xmlns="http://www.w3.org/2000/svg">'
        f'<defs>'
        f'<marker id="arrowLimeB" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L8 5 L0 9 z" fill="{MD["lime"]}"/></marker>'
        f'<marker id="arrowOrangeB" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L8 5 L0 9 z" fill="{MD["orange"]}"/></marker>'
        f'</defs>'
        f'<g transform="translate(26, 16)">'
        f'<path d="M0 6 L168 6 L168 112 L156 105 L144 112 L132 105 L120 112 L108 105 L96 112 L84 105 L72 112 L60 105 L48 112 L36 105 L24 112 L12 105 L0 112 Z" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'<text x="84" y="25" text-anchor="middle" fill="{MD["teal"]}" font-size="9.5" class="np-mono-svg">UNIT LEDGER (NIGHT)</text>'
        f'<line x1="14" y1="33" x2="154" y2="33" stroke="{MD["muted"]}" stroke-width="0.9" stroke-dasharray="3 2"/>'
        f'<text x="14" y="49" fill="{MD["cloud"]}" font-size="9.5" class="np-mono-svg">22% Margin   +₹99.29</text>'
        f'<text x="14" y="65" fill="{MD["cloud"]}" font-size="9.5" class="np-mono-svg">Deliv. Fee   +₹11.58</text>'
        f'<line x1="14" y1="74" x2="154" y2="74" stroke="{MD["lime"]}" stroke-width="1.2" class="np-line-draw"/>'
        f'<text x="14" y="92" fill="{MD["lime"]}" font-size="10.5" font-weight="bold" class="np-mono-svg">Net Rev      ₹110.87</text>'
        f'</g>'
        f'<path d="M204 68 Q 238 42, 268 66" fill="none" stroke="{MD["lime"]}" stroke-width="1.9" class="np-route-flow-fast" marker-end="url(#arrowLimeB)"/>'
        f'<g transform="translate(278, 22)">'
        f'<rect x="0" y="0" width="150" height="98" rx="8" fill="{MD["navy"]}" stroke="{MD["orange"]}" stroke-width="1.4" stroke-dasharray="5 3"/>'
        f'<circle cx="34" cy="36" r="14" fill="none" stroke="{MD["cloud"]}" stroke-width="1.6"/>'
        f'<path d="M20 36 C20 22, 48 22, 48 36 Z" fill="{MD["orange"]}" opacity="0.88" class="np-beacon-pulse"/>'
        f'<text x="60" y="34" fill="{MD["cloud"]}" font-size="10" class="np-mono-svg">RIDER SURGE</text>'
        f'<text x="60" y="50" fill="{MD["orange"]}" font-size="13" font-weight="bold" class="np-mono-svg">−₹58.00</text>'
        f'<text x="75" y="80" text-anchor="middle" fill="{MD["muted"]}" font-size="15" class="np-hand">vs ₹34.81 daytime</text>'
        f'</g>'
        f'<text x="444" y="76" fill="{MD["orange"]}" font-size="20" class="np-hand">−</text>'
        f'<g transform="translate(464, 22)">'
        f'<rect x="0" y="0" width="136" height="98" rx="8" fill="{MD["navy"]}" stroke="{MD["teal"]}" stroke-width="1.4"/>'
        f'<g transform="translate(0, 0)"><g class="np-parcel-float">'
        f'<polygon points="22,34 40,24 58,34 40,44" fill="{MD["teal"]}" opacity="0.35" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'<polygon points="22,34 40,44 40,62 22,52" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'<polygon points="58,34 40,44 40,62 58,52" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'</g></g>'
        f'<text x="68" y="36" fill="{MD["cloud"]}" font-size="10" class="np-mono-svg">PACKAGING</text>'
        f'<text x="68" y="52" fill="{MD["teal"]}" font-size="13" font-weight="bold" class="np-mono-svg">−₹7.00</text>'
        f'<text x="68" y="82" text-anchor="middle" fill="{MD["lime"]}" font-size="15" class="np-hand">Var CM = +₹45.87</text>'
        f'</g>'
        f'<text x="615" y="76" fill="{MD["orange"]}" font-size="20" class="np-hand">−</text>'
        f'<g transform="translate(634, 20)">'
        f'<rect x="0" y="0" width="186" height="102" rx="8" fill="{MD["slate"]}" stroke="{MD["orange"]}" stroke-width="1.6"/>'
        f'<rect x="14" y="22" width="38" height="34" rx="2" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'<path d="M12 22 L33 10 L54 22 Z" fill="{MD["orange"]}" opacity="0.88" class="np-beacon-pulse-alt"/>'
        f'<text x="64" y="32" fill="{MD["cloud"]}" font-size="9.5" class="np-mono-svg">STORE NIGHT FIXED</text>'
        f'<text x="64" y="49" fill="{MD["orange"]}" font-size="13" font-weight="bold" class="np-mono-svg">−₹70.23 / ord</text>'
        f'<text x="93" y="76" text-anchor="middle" fill="{MD["cloud"]}" font-size="14" class="np-hand">₹2,300 × 896 store-nights</text>'
        f'<text x="93" y="92" text-anchor="middle" fill="{MD["muted"]}" font-size="8.5" class="np-mono-svg">INCL. 0-ORDER GUARD</text>'
        f'</g>'
        f'<path d="M830 70 Q 856 70, 878 70" fill="none" stroke="{MD["orange"]}" stroke-width="2" class="np-route-flow-fast" marker-end="url(#arrowOrangeB)"/>'
        f'<g transform="translate(888, 16)">'
        f'<rect x="0" y="0" width="206" height="114" rx="10" fill="{MD["navy"]}" stroke="{MD["blue"]}" stroke-width="1.4"/>'
        f'<text x="16" y="24" fill="{MD["muted"]}" font-size="9" class="np-mono-svg">DAY vs NIGHT CM / ORDER</text>'
        f'<rect x="16" y="34" width="108" height="16" rx="3" fill="{MD["lime"]}" opacity="0.9"/>'
        f'<text x="130" y="46" fill="{MD["lime"]}" font-size="11" font-weight="bold" class="np-mono-svg">+₹94.88 Day</text>'
        f'<rect x="16" y="60" width="38" height="16" rx="3" fill="{MD["orange"]}"/>'
        f'<ellipse cx="104" cy="68" rx="46" ry="13" fill="none" stroke="{MD["orange"]}" stroke-width="1.7" class="np-circle-draw"/>'
        f'<text x="104" y="72" text-anchor="middle" fill="{MD["orange"]}" font-size="11" font-weight="bold" class="np-mono-svg">−₹24.36</text>'
        f'<text x="16" y="99" fill="{MD["cloud"]}" font-size="15" class="np-hand">Fixed rent flips margin negative</text>'
        f'</g>'
        f'</svg>'
    )
    _render_svg_card(svg, "Animated unit-economics flow diagram: Net revenue ledger minus rider, packaging, and night store fixed cost")


def render_experiment_illustration() -> None:
    """Section C: Animated split-path RCT routes, randomization cohort dots, and live W9->W16 decay trace."""
    svg = (
        f'<svg viewBox="0 0 1120 152" xmlns="http://www.w3.org/2000/svg">'
        f'<defs>'
        f'<marker id="arrowTealC" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L8 5 L0 9 z" fill="{MD["teal"]}"/></marker>'
        f'<marker id="arrowLimeC" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L8 5 L0 9 z" fill="{MD["lime"]}"/></marker>'
        f'</defs>'
        f'<g transform="translate(26, 20)">'
        f'<rect x="0" y="0" width="190" height="110" rx="10" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'<text x="95" y="22" text-anchor="middle" fill="{MD["teal"]}" font-size="9.5" class="np-mono-svg">RANDOMIZATION UNIT</text>'
        f'<circle cx="34" cy="44" r="4" fill="{MD["cloud"]}" class="np-beacon-pulse"/><circle cx="52" cy="44" r="4" fill="{MD["teal"]}" class="np-beacon-pulse-alt"/>'
        f'<circle cx="70" cy="44" r="4" fill="{MD["cloud"]}" class="np-beacon-pulse"/><circle cx="88" cy="44" r="4" fill="{MD["orange"]}" class="np-beacon-pulse-alt"/>'
        f'<circle cx="106" cy="44" r="4" fill="{MD["cloud"]}" class="np-beacon-pulse"/><circle cx="124" cy="44" r="4" fill="{MD["lime"]}" class="np-beacon-pulse-alt"/>'
        f'<circle cx="142" cy="44" r="4" fill="{MD["cloud"]}" class="np-beacon-pulse"/><circle cx="160" cy="44" r="4" fill="{MD["blue"]}" class="np-beacon-pulse-alt"/>'
        f'<text x="95" y="72" text-anchor="middle" fill="{MD["cloud"]}" font-size="13" font-weight="bold" class="np-mono-svg">42,000 customer_id</text>'
        f'<text x="95" y="92" text-anchor="middle" fill="{MD["lime"]}" font-size="15" class="np-hand">Zero-order users preserved!</text>'
        f'</g>'
        f'<circle cx="268" cy="75" r="20" fill="{MD["navy"]}" stroke="{MD["lime"]}" stroke-width="1.8" class="np-node-pop"/>'
        f'<text x="268" y="79" text-anchor="middle" fill="{MD["lime"]}" font-size="11" font-weight="bold" class="np-mono-svg">50/50</text>'
        f'<line x1="216" y1="75" x2="246" y2="75" stroke="{MD["cloud"]}" stroke-width="1.6"/>'
        f'<path d="M288 68 C 335 28, 385 28, 434 36" fill="none" stroke="{MD["teal"]}" stroke-width="2.2" class="np-route-flow-fast" marker-end="url(#arrowTealC)"/>'
        f'<g transform="translate(442, 12)">'
        f'<rect x="0" y="0" width="308" height="54" rx="8" fill="{MD["navy"]}" stroke="{MD["teal"]}" stroke-width="1.6"/>'
        f'<text x="12" y="21" fill="{MD["teal"]}" font-size="10.5" font-weight="bold" class="np-mono-svg">TREATMENT · ₹0 FEE (n=21,098)</text>'
        f'<text x="12" y="40" fill="{MD["cloud"]}" font-size="10.5" class="np-mono-svg">0.7467 ord/user</text>'
        f'<text x="128" y="40" fill="{MD["lime"]}" font-size="14" class="np-hand">+14.85% lift · −33.1% CM</text>'
        f'</g>'
        f'<path d="M288 84 C 335 120, 385 120, 434 112" fill="none" stroke="{MD["lime"]}" stroke-width="2" class="np-route-flow" marker-end="url(#arrowLimeC)"/>'
        f'<g transform="translate(442, 84)">'
        f'<rect x="0" y="0" width="308" height="54" rx="8" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'<text x="12" y="21" fill="{MD["cloud"]}" font-size="10.5" font-weight="bold" class="np-mono-svg">CONTROL · ₹25 FEE (n=20,902)</text>'
        f'<text x="12" y="40" fill="{MD["cloud"]}" font-size="10.5" class="np-mono-svg">0.6501 ord/user</text>'
        f'<text x="134" y="40" fill="{MD["teal"]}" font-size="14" class="np-hand">+₹38.44 var CM / user</text>'
        f'</g>'
        f'<g transform="translate(768, 14)">'
        f'<rect x="0" y="0" width="326" height="122" rx="10" fill="{MD["slate"]}" stroke="{MD["border"]}" stroke-width="1.4"/>'
        f'<text x="14" y="20" fill="{MD["lime"]}" font-size="9.5" class="np-mono-svg">WELCH t = 6.39 · p = 1.66e-10 · 95% CI</text>'
        f'<line x1="20" y1="88" x2="206" y2="88" stroke="{MD["muted"]}" stroke-width="1.1" stroke-dasharray="3 3"/>'
        f'<path d="M24 48 L52 56 L80 72 L108 69 L136 74 L164 71 L192 80 L216 88" fill="none" stroke="{MD["orange"]}" stroke-width="2.6" stroke-linecap="round" class="np-line-draw"/>'
        f'<circle cx="24" cy="48" r="3.5" fill="{MD["lime"]}" class="np-node-pop"/><circle cx="216" cy="88" r="4.2" fill="{MD["orange"]}" class="np-node-pop"/>'
        f'<text x="34" y="42" fill="{MD["lime"]}" font-size="13" class="np-hand">W9: +36.6%</text>'
        f'<text x="224" y="88" fill="{MD["orange"]}" font-size="14.5" class="np-hand">W16: −0.03%</text>'
        f'<text x="14" y="110" fill="{MD["cloud"]}" font-size="14.5" class="np-hand">Demand proven, habit refuted!</text>'
        f'</g>'
        f'</svg>'
    )
    _render_svg_card(svg, "Animated Experiment Lab split-path diagram comparing free delivery versus ₹25 control routes and Week 9 to 16 decay")


def render_cities_illustration() -> None:
    """Section D: 4 distinctive animated urban skylines & store-to-customer network sketches."""
    svg = (
        f'<svg viewBox="0 0 1120 148" xmlns="http://www.w3.org/2000/svg">'
        f'<g transform="translate(20, 14)">'
        f'<rect x="0" y="0" width="256" height="120" rx="10" fill="{MD["navy"]}" stroke="{MD["lime"]}" stroke-width="1.5"/>'
        f'<path d="M18 82 L18 52 L34 52 L34 38 L52 38 L52 82 M58 82 L58 46 L76 46 L76 82" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.1"/>'
        f'<circle cx="96" cy="68" r="9" fill="{MD["teal"]}" opacity="0.5" class="np-beacon-pulse"/><line x1="96" y1="68" x2="96" y2="82" stroke="{MD["teal"]}" stroke-width="1.4"/>'
        f'<path d="M135 42 L185 32 L218 58 L165 72 Z" fill="none" stroke="{MD["lime"]}" stroke-width="1.6" class="np-route-flow-fast"/>'
        f'<circle cx="135" cy="42" r="4" fill="{MD["lime"]}" class="np-node-pop"/><circle cx="185" cy="32" r="4" fill="{MD["teal"]}" class="np-node-pop"/><circle cx="218" cy="58" r="4" fill="{MD["lime"]}"/><circle cx="165" cy="72" r="4" fill="{MD["cloud"]}"/>'
        f'<text x="16" y="22" fill="{MD["lime"]}" font-size="11" font-weight="bold" class="np-mono-svg">#1 BENGALURU</text>'
        f'<text x="16" y="106" fill="{MD["cloud"]}" font-size="15" class="np-hand">44.9/night · Clears BE @ ₹25</text>'
        f'</g>'
        f'<g transform="translate(294, 14)">'
        f'<rect x="0" y="0" width="256" height="120" rx="10" fill="{MD["navy"]}" stroke="{MD["teal"]}" stroke-width="1.5"/>'
        f'<path d="M14 82 Q 42 40, 74 82 M44 46 L44 82 M28 64 L44 46 L60 64" fill="none" stroke="{MD["teal"]}" stroke-width="1.5"/>'
        f'<rect x="82" y="34" width="20" height="48" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.1"/>'
        f'<rect x="106" y="48" width="18" height="34" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.1"/>'
        f'<path d="M145 44 L198 40 L216 68 L156 68 Z" fill="none" stroke="{MD["teal"]}" stroke-width="1.5" class="np-route-flow"/>'
        f'<circle cx="145" cy="44" r="4" fill="{MD["teal"]}" class="np-node-pop"/><circle cx="198" cy="40" r="4" fill="{MD["cloud"]}"/><circle cx="216" cy="68" r="4" fill="{MD["teal"]}" class="np-beacon-pulse-alt"/>'
        f'<text x="16" y="22" fill="{MD["teal"]}" font-size="11" font-weight="bold" class="np-mono-svg">#2 MUMBAI</text>'
        f'<text x="16" y="106" fill="{MD["cloud"]}" font-size="15" class="np-hand">40.1/night · −₹3.71 from BE</text>'
        f'</g>'
        f'<g transform="translate(568, 14)">'
        f'<rect x="0" y="0" width="256" height="120" rx="10" fill="{MD["navy"]}" stroke="{MD["orange"]}" stroke-width="1.3"/>'
        f'<polygon points="20,82 32,34 46,34 52,82" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.1"/>'
        f'<rect x="58" y="42" width="22" height="40" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.1"/>'
        f'<line x1="136" y1="42" x2="210" y2="66" stroke="{MD["orange"]}" stroke-width="1.4" class="np-route-flow-slow"/>'
        f'<circle cx="136" cy="42" r="4" fill="{MD["orange"]}" class="np-beacon-pulse"/><circle cx="210" cy="66" r="3.8" fill="{MD["muted"]}"/>'
        f'<text x="16" y="22" fill="{MD["orange"]}" font-size="11" font-weight="bold" class="np-mono-svg">#3 GURUGRAM</text>'
        f'<text x="16" y="106" fill="{MD["orange"]}" font-size="15" class="np-hand">23.4/night · Sparse grid (4→2)</text>'
        f'</g>'
        f'<g transform="translate(842, 14)">'
        f'<rect x="0" y="0" width="258" height="120" rx="10" fill="{MD["navy"]}" stroke="{MD["orange"]}" stroke-width="1.6"/>'
        f'<rect x="24" y="48" width="54" height="34" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.1"/>'
        f'<path d="M24 48 L24 32 M78 48 L78 32 M40 82 L40 62 A11 11 0 0 1 62 62 L62 82" fill="none" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<circle cx="24" cy="30" r="3" fill="{MD["orange"]}" class="np-beacon-pulse"/><circle cx="78" cy="30" r="3" fill="{MD["orange"]}" class="np-beacon-pulse-alt"/>'
        f'<line x1="134" y1="52" x2="214" y2="52" stroke="{MD["orange"]}" stroke-width="1.4" class="np-route-flow-slow"/>'
        f'<circle cx="134" cy="52" r="4" fill="{MD["orange"]}" class="np-beacon-pulse"/><circle cx="214" cy="52" r="3.8" fill="{MD["muted"]}"/>'
        f'<ellipse cx="174" cy="34" rx="46" ry="11" fill="none" stroke="{MD["orange"]}" stroke-width="1.4" class="np-circle-draw"/>'
        f'<text x="174" y="38" text-anchor="middle" fill="{MD["orange"]}" font-size="9" class="np-mono-svg">−₹54.67/ORD</text>'
        f'<text x="16" y="22" fill="{MD["orange"]}" font-size="11" font-weight="bold" class="np-mono-svg">#4 HYDERABAD</text>'
        f'<text x="16" y="106" fill="{MD["orange"]}" font-size="15" class="np-hand">22.6/night · ₹101.80 store cost</text>'
        f'</g>'
        f'</svg>'
    )
    _render_svg_card(svg, "Animated four-city urban skylines and dark-store route density sketches")


def render_customers_illustration() -> None:
    """Section E: Animated repeat-order orbit loop, floating basket, and cohort overlap."""
    svg = (
        f'<svg viewBox="0 0 1120 148" xmlns="http://www.w3.org/2000/svg">'
        f'<defs><marker id="arrowTealE" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L8 5 L0 9 z" fill="{MD["teal"]}"/></marker></defs>'
        f'<g transform="translate(36, 22)"><g class="np-parcel-float">'
        f'<path d="M12 36 L82 36 L74 82 L20 82 Z" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.6" stroke-linejoin="round"/>'
        f'<path d="M26 36 L38 14 M68 36 L56 14" stroke="{MD["teal"]}" stroke-width="2" stroke-linecap="round"/>'
        f'<rect x="28" y="22" width="14" height="14" rx="2" fill="{MD["lime"]}" opacity="0.88"/>'
        f'<circle cx="56" cy="28" r="7" fill="{MD["orange"]}" opacity="0.88"/>'
        f'<line x1="28" y1="50" x2="66" y2="50" stroke="{MD["teal"]}" stroke-width="1.3"/><line x1="30" y1="62" x2="64" y2="62" stroke="{MD["teal"]}" stroke-width="1.3"/>'
        f'</g><text x="47" y="104" text-anchor="middle" fill="{MD["cloud"]}" font-size="9.5" class="np-mono-svg">8,968 NIGHT SHOPPERS</text></g>'
        f'<g transform="translate(220, 16)">'
        f'<rect x="0" y="34" width="136" height="50" rx="8" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'<text x="68" y="55" text-anchor="middle" fill="{MD["cloud"]}" font-size="10.5" font-weight="bold" class="np-mono-svg">1st NIGHT ORDER</text>'
        f'<text x="68" y="72" text-anchor="middle" fill="{MD["muted"]}" font-size="9.5" class="np-mono-svg">1,281 (1x only)</text>'
        f'<path d="M142 46 C 210 4, 290 4, 344 36" fill="none" stroke="{MD["teal"]}" stroke-width="2.2" class="np-route-flow-fast" marker-end="url(#arrowTealE)"/>'
        f'<path d="M344 76 C 290 116, 210 116, 142 74" fill="none" stroke="{MD["lime"]}" stroke-width="2.2" class="np-route-flow" marker-end="url(#arrowTealE)"/>'
        f'<ellipse cx="244" cy="58" rx="56" ry="18" fill="{MD["slate"]}" stroke="{MD["lime"]}" stroke-width="1.6" class="np-node-pop"/>'
        f'<text x="244" y="62" text-anchor="middle" fill="{MD["lime"]}" font-size="12" font-weight="bold" class="np-mono-svg">85.72% REPEAT</text>'
        f'<rect x="352" y="34" width="144" height="50" rx="8" fill="{MD["navy"]}" stroke="{MD["teal"]}" stroke-width="1.6"/>'
        f'<text x="424" y="55" text-anchor="middle" fill="{MD["teal"]}" font-size="10.5" font-weight="bold" class="np-mono-svg">2+ REPEAT ORDERS</text>'
        f'<text x="424" y="72" text-anchor="middle" fill="{MD["lime"]}" font-size="9.5" class="np-mono-svg">7,687 loyal cohort</text>'
        f'</g>'
        f'<g transform="translate(756, 16)">'
        f'<rect x="0" y="0" width="336" height="116" rx="10" fill="{MD["slate"]}" stroke="{MD["orange"]}" stroke-width="1.4" stroke-dasharray="5 3"/>'
        f'<circle cx="48" cy="44" r="22" fill="none" stroke="{MD["teal"]}" stroke-width="1.6" class="np-beacon-pulse"/>'
        f'<circle cx="72" cy="44" r="22" fill="none" stroke="{MD["lime"]}" stroke-width="1.6" class="np-beacon-pulse-alt"/>'
        f'<text x="60" y="48" text-anchor="middle" fill="{MD["cloud"]}" font-size="9" class="np-mono-svg">7,740</text>'
        f'<text x="112" y="36" fill="{MD["cloud"]}" font-size="10" class="np-mono-svg">86.3% shop BOTH Day &amp; Night</text>'
        f'<text x="112" y="53" fill="{MD["teal"]}" font-size="10" class="np-mono-svg">27% night adoption in 6+ day tier</text>'
        f'<text x="18" y="88" fill="{MD["orange"]}" font-size="16" class="np-hand">Note: 8-wk descriptive repeat ≠ causal habit!</text>'
        f'<line x1="18" y1="95" x2="310" y2="95" stroke="{MD["orange"]}" stroke-width="1.3" class="np-line-draw"/>'
        f'</g>'
        f'</svg>'
    )
    _render_svg_card(svg, "Animated customer behaviour journey showing grocery basket, 85.72% repeat-order cycle loop, and Day-Night cohort overlap")


def render_operations_illustration() -> None:
    """Section F: Animated demand concentration bars, sweeping 15m vs 10m SLA stopwatches, pulsing refund crate."""
    svg = (
        f'<svg viewBox="0 0 1120 144" xmlns="http://www.w3.org/2000/svg">'
        f'<g transform="translate(36, 16)">'
        f'<rect x="0" y="0" width="320" height="112" rx="10" fill="{MD["navy"]}" stroke="{MD["border"]}" stroke-width="1.4"/>'
        f'<text x="16" y="22" fill="{MD["teal"]}" font-size="9.5" class="np-mono-svg">NIGHT DEMAND CONCENTRATION</text>'
        f'<rect x="16" y="34" width="118" height="24" rx="4" fill="{MD["teal"]}" class="np-beacon-pulse"/>'
        f'<rect x="138" y="34" width="84" height="24" rx="4" fill="{MD["teal"]}" opacity="0.7" class="np-beacon-pulse-alt"/>'
        f'<rect x="226" y="34" width="50" height="24" rx="4" fill="{MD["lime"]}" opacity="0.7"/>'
        f'<rect x="280" y="34" width="26" height="24" rx="4" fill="{MD["orange"]}" class="np-beacon-pulse"/>'
        f'<text x="75" y="50" text-anchor="middle" fill="{MD["navy"]}" font-size="9" font-weight="bold" class="np-mono-svg">00h: 41.9%</text>'
        f'<text x="180" y="50" text-anchor="middle" fill="{MD["navy"]}" font-size="9" font-weight="bold" class="np-mono-svg">01h: 30.0%</text>'
        f'<text x="293" y="50" text-anchor="middle" fill="{MD["navy"]}" font-size="8" font-weight="bold" class="np-mono-svg">03h</text>'
        f'<text x="16" y="84" fill="{MD["lime"]}" font-size="16" class="np-hand">71.8% arrive 00:00–01:59 IST</text>'
        f'<text x="16" y="102" fill="{MD["orange"]}" font-size="10" class="np-mono-svg">03:00–04:00: 10.1% orders, 3.26% refund peak</text>'
        f'</g>'
        f'<g transform="translate(384, 16)">'
        f'<rect x="0" y="0" width="352" height="112" rx="10" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<circle cx="56" cy="56" r="30" fill="{MD["navy"]}" stroke="{MD["teal"]}" stroke-width="2"/>'
        f'<line x1="56" y1="56" x2="56" y2="30" stroke="{MD["teal"]}" stroke-width="1.5" opacity="0.6" class="np-clock-sweep"/>'
        f'<text x="56" y="53" text-anchor="middle" fill="{MD["teal"]}" font-size="11" font-weight="bold" class="np-mono-svg">15m</text>'
        f'<text x="56" y="67" text-anchor="middle" fill="{MD["muted"]}" font-size="8" class="np-mono-svg">NIGHT SLA</text>'
        f'<text x="108" y="60" fill="{MD["cloud"]}" font-size="14" class="np-mono-svg">vs</text>'
        f'<circle cx="154" cy="56" r="30" fill="{MD["navy"]}" stroke="{MD["lime"]}" stroke-width="2"/>'
        f'<line x1="154" y1="56" x2="154" y2="30" stroke="{MD["lime"]}" stroke-width="1.5" opacity="0.6" class="np-clock-sweep"/>'
        f'<text x="154" y="53" text-anchor="middle" fill="{MD["lime"]}" font-size="11" font-weight="bold" class="np-mono-svg">10m</text>'
        f'<text x="154" y="67" text-anchor="middle" fill="{MD["muted"]}" font-size="8" class="np-mono-svg">DAY SLA</text>'
        f'<text x="200" y="34" fill="{MD["cloud"]}" font-size="9.5" class="np-mono-svg">THE SLA ILLUSION</text>'
        f'<text x="200" y="54" fill="{MD["lime"]}" font-size="10.5" class="np-mono-svg">Actual: 12.51m vs 9.12m</text>'
        f'<text x="200" y="76" fill="{MD["orange"]}" font-size="15" class="np-hand">Only 28.35% night ≤10m!</text>'
        f'<text x="200" y="96" fill="{MD["muted"]}" font-size="8.5" class="np-mono-svg">5m wider SLA drives 80.3% OTD</text>'
        f'</g>'
        f'<g transform="translate(764, 16)">'
        f'<rect x="0" y="0" width="326" height="112" rx="10" fill="{MD["navy"]}" stroke="{MD["orange"]}" stroke-width="1.4"/>'
        f'<rect x="20" y="28" width="44" height="44" rx="4" fill="{MD["slate"]}" stroke="{MD["orange"]}" stroke-width="1.6" class="np-beacon-pulse"/>'
        f'<path d="M32 40 L52 60 M52 40 L32 60" stroke="{MD["orange"]}" stroke-width="2.2" stroke-linecap="round"/>'
        f'<text x="78" y="36" fill="{MD["orange"]}" font-size="10.5" font-weight="bold" class="np-mono-svg">4.62% NIGHT REFUND RATE</text>'
        f'<text x="78" y="54" fill="{MD["cloud"]}" font-size="9.5" class="np-mono-svg">On-time: 4.68% | Late: 4.40%</text>'
        f'<text x="78" y="80" fill="{MD["lime"]}" font-size="16" class="np-hand">Pick/cold-chain defects, not speed!</text>'
        f'<text x="78" y="98" fill="{MD["muted"]}" font-size="8.5" class="np-mono-svg">HIGHEST: SHYD03 (3.35%) · SGUR03 (3.08%)</text>'
        f'</g>'
        f'</svg>'
    )
    _render_svg_card(svg, "Animated Operations Intelligence diagram showing midnight demand peak, 15m vs 10m SLA stopwatches, and refund crate")


def render_simulator_illustration() -> None:
    """Section G: Cruising night rider, animated scenario levers, and tilting break-even scale."""
    svg = (
        f'<svg viewBox="0 0 1120 150" xmlns="http://www.w3.org/2000/svg">'
        f'<defs><marker id="arrowLimeG" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L8 5 L0 9 z" fill="{MD["lime"]}"/></marker></defs>'
        f'<g transform="translate(24, 18)">'
        f'<rect x="0" y="0" width="248" height="114" rx="10" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<text x="14" y="18" fill="{MD["teal"]}" font-size="9" class="np-mono-svg">NIGHTSHIFT SCENARIO ENGINE</text>'
        f'<path d="M22 92 L22 36 L34 36" fill="none" stroke="{MD["muted"]}" stroke-width="2"/>'
        f'<polygon points="34,36 16,92 52,92" fill="{MD["lime"]}" opacity="0.14" class="np-beacon-pulse"/>'
        f'<path d="M16 92 L232 92" stroke="{MD["teal"]}" stroke-width="2" class="np-route-flow-fast"/>'
        f'<g transform="translate(82, 48)"><g class="np-scooter-cruise"><g class="np-scooter-bob">'
        f'<circle cx="12" cy="34" r="7" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.8"/>'
        f'<circle cx="46" cy="34" r="7" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.8"/>'
        f'<path d="M12 34 L22 23 L38 23 L46 34 M38 23 L35 12 L42 10" fill="none" stroke="{MD["orange"]}" stroke-width="2.2" stroke-linecap="round"/>'
        f'<rect x="4" y="13" width="14" height="10" rx="2" fill="{MD["teal"]}" stroke="{MD["cloud"]}" stroke-width="1.2"/>'
        f'<polygon points="45,11 74,5 74,19" fill="{MD["lime"]}" opacity="0.28" class="np-beacon-pulse"/>'
        f'</g></g></g>'
        f'<text x="124" y="108" text-anchor="middle" fill="{MD["cloud"]}" font-size="13.5" class="np-hand">Adjust unit-economics levers</text>'
        f'</g>'
        f'<g transform="translate(298, 18)">'
        f'<rect x="0" y="0" width="386" height="114" rx="10" fill="{MD["navy"]}" stroke="{MD["teal"]}" stroke-width="1.4"/>'
        f'<text x="18" y="22" fill="{MD["lime"]}" font-size="9.5" class="np-mono-svg">SIMULATION LEVERS → BREAK-EVEN SHIFT</text>'
        f'<line x1="20" y1="44" x2="150" y2="44" stroke="{MD["slate"]}" stroke-width="4" stroke-linecap="round"/>'
        f'<circle cx="116" cy="44" r="6" fill="{MD["lime"]}" class="np-node-pop"/><text x="164" y="48" fill="{MD["cloud"]}" font-size="10" class="np-mono-svg">Delivery Fee: ₹0 → ₹25 ↑</text>'
        f'<line x1="20" y1="68" x2="150" y2="68" stroke="{MD["slate"]}" stroke-width="4" stroke-linecap="round"/>'
        f'<circle cx="72" cy="68" r="6" fill="{MD["teal"]}" class="np-node-pop"/><text x="164" y="72" fill="{MD["cloud"]}" font-size="10" class="np-mono-svg">Hub Stores: 4 → 2 / city ↓</text>'
        f'<line x1="20" y1="92" x2="150" y2="92" stroke="{MD["slate"]}" stroke-width="4" stroke-linecap="round"/>'
        f'<circle cx="62" cy="92" r="6" fill="{MD["orange"]}" class="np-node-pop"/><text x="164" y="96" fill="{MD["cloud"]}" font-size="10" class="np-mono-svg">Refunds: 2.72% → 1.81% ↓</text>'
        f'</g>'
        f'<path d="M692 75 L724 75" fill="none" stroke="{MD["lime"]}" stroke-width="2" class="np-route-flow-fast" marker-end="url(#arrowLimeG)"/>'
        f'<g transform="translate(734, 18)">'
        f'<rect x="0" y="0" width="360" height="114" rx="10" fill="{MD["slate"]}" stroke="{MD["lime"]}" stroke-width="1.5"/>'
        f'<line x1="58" y1="84" x2="58" y2="34" stroke="{MD["cloud"]}" stroke-width="2"/>'
        f'<line x1="36" y1="84" x2="80" y2="84" stroke="{MD["cloud"]}" stroke-width="2"/>'
        f'<g transform="translate(58, 35)"><g class="np-seesaw-tilt">'
        f'<line x1="-36" y1="0" x2="36" y2="0" stroke="{MD["lime"]}" stroke-width="2.2"/>'
        f'<path d="M-44 2 L-28 2 L-36 16 Z" fill="{MD["orange"]}"/><path d="M28 2 L44 2 L36 16 Z" fill="{MD["lime"]}"/>'
        f'</g></g>'
        f'<text x="116" y="34" fill="{MD["orange"]}" font-size="10" class="np-mono-svg">Baseline: −₹714,893 (50.1/nt BE)</text>'
        f'<text x="116" y="58" fill="{MD["lime"]}" font-size="11" font-weight="bold" class="np-mono-svg">Upside:   +₹591,954 (38.9/nt BE)</text>'
        f'<text x="116" y="88" fill="{MD["cloud"]}" font-size="15" class="np-hand">Deterministic sensitivity — not forecast</text>'
        f'<line x1="116" y1="94" x2="338" y2="94" stroke="{MD["lime"]}" stroke-width="1.3" class="np-line-draw"/>'
        f'</g>'
        f'</svg>'
    )
    _render_svg_card(svg, "Animated NightShift Simulator illustration with cruising scooter, pulsing lever sliders, and tilting break-even scale")


def render_evidence_illustration() -> None:
    """Section H: Animated 5-stage DuckDB cleaning pipeline & scanning magnifying glass over +6h refund audit."""
    svg = (
        f'<svg viewBox="0 0 1120 156" xmlns="http://www.w3.org/2000/svg">'
        f'<defs><marker id="arrowPipeH" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 1 L8 5 L0 9 z" fill="{MD["teal"]}"/></marker></defs>'
        f'<g transform="translate(18, 12)">'
        f'<rect x="0" y="0" width="144" height="58" rx="7" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<text x="72" y="21" text-anchor="middle" fill="{MD["cloud"]}" font-size="9" class="np-mono-svg">1. RAW ORDERS.CSV</text>'
        f'<text x="72" y="42" text-anchor="middle" fill="{MD["blue"]}" font-size="12" font-weight="bold" class="np-mono-svg">340,249 rows</text>'
        f'<line x1="146" y1="29" x2="174" y2="29" stroke="{MD["teal"]}" stroke-width="1.8" class="np-route-flow-fast" marker-end="url(#arrowPipeH)"/>'
        f'<rect x="178" y="0" width="166" height="58" rx="7" fill="{MD["slate"]}" stroke="{MD["teal"]}" stroke-width="1.3"/>'
        f'<text x="261" y="21" text-anchor="middle" fill="{MD["teal"]}" font-size="9" class="np-mono-svg">2. UTC→IST &amp; CITIES</text>'
        f'<text x="261" y="42" text-anchor="middle" fill="{MD["cloud"]}" font-size="10.5" class="np-mono-svg">102,224 UTC · 13 aliases</text>'
        f'<line x1="346" y1="29" x2="374" y2="29" stroke="{MD["teal"]}" stroke-width="1.8" class="np-route-flow-fast" marker-end="url(#arrowPipeH)"/>'
        f'<rect x="378" y="0" width="166" height="58" rx="7" fill="{MD["slate"]}" stroke="{MD["orange"]}" stroke-width="1.3"/>'
        f'<text x="461" y="21" text-anchor="middle" fill="{MD["orange"]}" font-size="9" class="np-mono-svg">3. DEDUP + TEST</text>'
        f'<text x="461" y="42" text-anchor="middle" fill="{MD["cloud"]}" font-size="10.5" class="np-mono-svg">−3,702 dup · −900 test</text>'
        f'<line x1="546" y1="29" x2="574" y2="29" stroke="{MD["teal"]}" stroke-width="1.8" class="np-route-flow-fast" marker-end="url(#arrowPipeH)"/>'
        f'<rect x="578" y="0" width="174" height="58" rx="7" fill="{MD["slate"]}" stroke="{MD["lime"]}" stroke-width="1.3"/>'
        f'<text x="665" y="21" text-anchor="middle" fill="{MD["lime"]}" font-size="9" class="np-mono-svg">4. LINK −R REFUNDS</text>'
        f'<text x="665" y="42" text-anchor="middle" fill="{MD["cloud"]}" font-size="10.5" class="np-mono-svg">10,005 (+6h lag fixed)</text>'
        f'<line x1="754" y1="29" x2="782" y2="29" stroke="{MD["teal"]}" stroke-width="1.8" class="np-route-flow-fast" marker-end="url(#arrowPipeH)"/>'
        f'<rect x="786" y="0" width="296" height="58" rx="7" fill="{MD["navy"]}" stroke="{MD["lime"]}" stroke-width="1.6"/>'
        f'<text x="934" y="21" text-anchor="middle" fill="{MD["lime"]}" font-size="9.5" font-weight="bold" class="np-mono-svg">5. DUCKDB CLEAN DELIVERED + GRID</text>'
        f'<text x="934" y="43" text-anchor="middle" fill="{MD["cloud"]}" font-size="11.5" font-weight="bold" class="np-mono-svg">316,981 orders · 896 store-nights</text>'
        f'</g>'
        f'<g transform="translate(18, 82)">'
        f'<rect x="0" y="0" width="332" height="60" rx="8" fill="{MD["navy"]}" stroke="{MD["border"]}" stroke-width="1.2"/>'
        f'<g transform="translate(36, 28)"><g class="np-magnifier-scan">'
        f'<circle cx="0" cy="0" r="15" fill="rgba(45,212,191,0.16)" stroke="{MD["teal"]}" stroke-width="2.4"/>'
        f'<line x1="11" y1="11" x2="21" y2="21" stroke="{MD["orange"]}" stroke-width="4" stroke-linecap="round"/>'
        f'</g></g>'
        f'<text x="68" y="24" fill="{MD["orange"]}" font-size="9.5" class="np-mono-svg">O0306630-R −₹369.65 · +6:00:00 lag</text>'
        f'<text x="68" y="45" fill="{MD["lime"]}" font-size="14" class="np-hand">4,303 night/day misclassifications prevented ✓</text>'
        f'<rect x="352" y="0" width="236" height="60" rx="8" fill="{MD["slate"]}" stroke="{MD["lime"]}" stroke-width="1.2"/>'
        f'<text x="470" y="24" text-anchor="middle" fill="{MD["lime"]}" font-size="10.5" font-weight="bold" class="np-mono-svg">0 NORMALIZED CONFLICTS</text>'
        f'<text x="470" y="46" text-anchor="middle" fill="{MD["cloud"]}" font-size="14" class="np-hand">1,133 exact + 2,569 cross-system ✓</text>'
        f'<rect x="608" y="0" width="236" height="60" rx="8" fill="{MD["slate"]}" stroke="{MD["teal"]}" stroke-width="1.2"/>'
        f'<text x="726" y="24" text-anchor="middle" fill="{MD["teal"]}" font-size="10.5" font-weight="bold" class="np-mono-svg">16 × 56 STORE-NIGHT GRID</text>'
        f'<text x="726" y="46" text-anchor="middle" fill="{MD["cloud"]}" font-size="14" class="np-hand">0-order store-night guard active ✓</text>'
        f'<rect x="864" y="0" width="218" height="60" rx="8" fill="{MD["slate"]}" stroke="{MD["orange"]}" stroke-width="1.2"/>'
        f'<text x="973" y="24" text-anchor="middle" fill="{MD["orange"]}" font-size="10.5" font-weight="bold" class="np-mono-svg">12 SQL QUERIES</text>'
        f'<text x="973" y="46" text-anchor="middle" fill="{MD["cloud"]}" font-size="14" class="np-hand">100% SQL-to-Python parity ✓</text>'
        f'</g>'
        f'</svg>'
    )
    _render_svg_card(svg, "Animated 5-stage DuckDB data cleaning pipeline and scanning magnifying glass audit")


def render_timeline_ribbon() -> None:
    """Animated 16-week trend timeline strip placed above the weekly trajectory chart."""
    svg = (
        f'<svg viewBox="0 0 960 64" xmlns="http://www.w3.org/2000/svg">'
        f'<line x1="28" y1="34" x2="932" y2="34" stroke="{MD["border"]}" stroke-width="2" class="np-route-flow"/>'
        f'<circle cx="72" cy="34" r="5.5" fill="{MD["blue"]}" class="np-beacon-pulse"/>'
        f'<text x="86" y="25" fill="{MD["cloud"]}" font-size="10.5" class="np-mono-svg">W1–W8 PRE-LAUNCH (3 Aug–27 Sep)</text>'
        f'<text x="86" y="49" fill="{MD["muted"]}" font-size="15" class="np-hand">Day only · 2,558 orders/day · ₹577 AOV</text>'
        f'<circle cx="430" cy="34" r="6.5" fill="{MD["orange"]}" class="np-node-pop"/>'
        f'<text x="446" y="25" fill="{MD["orange"]}" font-size="10.5" font-weight="bold" class="np-mono-svg">W9 LAUNCH (28 Sep 00:00 IST)</text>'
        f'<text x="446" y="49" fill="{MD["lime"]}" font-size="15" class="np-hand">16 night stores + 42k RCT (+36.6% spike)</text>'
        f'<circle cx="748" cy="34" r="5.5" fill="{MD["teal"]}" class="np-beacon-pulse-alt"/>'
        f'<text x="764" y="25" fill="{MD["teal"]}" font-size="10.5" class="np-mono-svg">W16 END (22 Nov)</text>'
        f'<text x="764" y="49" fill="{MD["orange"]}" font-size="15" class="np-hand">RCT lift fades to −0.03%</text>'
        f'</svg>'
    )
    _render_svg_card(svg, "Animated 16-week timeline annotation highlighting W1-W8 pre-launch, W9 midnight launch, and W16 RCT fade", card_cls="np-micro-card")


def render_refund_doublecount_diagram() -> None:
    """Compact Economics Explorer sensitivity diagram clarifying zero double-counting of refunds."""
    svg = (
        f'<svg viewBox="0 0 960 66" xmlns="http://www.w3.org/2000/svg">'
        f'<rect x="10" y="8" width="295" height="50" rx="8" fill="{MD["navy"]}" stroke="{MD["teal"]}" stroke-width="1.3"/>'
        f'<text x="157" y="28" text-anchor="middle" fill="{MD["teal"]}" font-size="9.5" font-weight="bold" class="np-mono-svg">PRIMARY: 22% NET-GMV BASIS</text>'
        f'<text x="157" y="46" text-anchor="middle" fill="{MD["cloud"]}" font-size="13.5" class="np-hand">0.22 × (GMV − Refund − Disc) → −₹24.36/ord</text>'
        f'<rect x="330" y="8" width="305" height="50" rx="8" fill="{MD["navy"]}" stroke="{MD["orange"]}" stroke-width="1.3"/>'
        f'<text x="482" y="28" text-anchor="middle" fill="{MD["orange"]}" font-size="9.5" font-weight="bold" class="np-mono-svg">1P SENSITIVITY: −100% UNRECOVERED</text>'
        f'<text x="482" y="46" text-anchor="middle" fill="{MD["cloud"]}" font-size="13.5" class="np-hand">0.22 margin + 0.78 COGS lost → −₹34.44/ord</text>'
        f'<rect x="660" y="8" width="290" height="50" rx="8" fill="{MD["slate"]}" stroke="{MD["red"]}" stroke-width="1.3" stroke-dasharray="4 3"/>'
        f'<text x="805" y="28" text-anchor="middle" fill="{MD["red"]}" font-size="9.5" font-weight="bold" class="np-mono-svg">AVOIDED TRAP: 122% DOUBLE-COUNT</text>'
        f'<text x="805" y="46" text-anchor="middle" fill="{MD["muted"]}" font-size="13.5" class="np-hand">Never subtract 0.22×R AND 1.00×R!</text>'
        f'</svg>'
    )
    _render_svg_card(svg, "Refund accounting reconciliation diagram contrasting 22% commission base vs 100% 1P loss without double-counting", card_cls="np-micro-card")


def render_simulator_breakeven_gauge(orders_per_night: float, breakeven: float) -> None:
    """Compact live break-even threshold gauge updating dynamically with simulator levers."""
    max_scale = max(80.0, orders_per_night * 1.15, breakeven * 1.25 if breakeven < 200 else 80.0)
    x_start = 240.0
    bar_w = 480.0
    x_act = min(x_start + bar_w, max(x_start, x_start + (orders_per_night / max_scale) * bar_w))
    x_be = min(x_start + bar_w, max(x_start, x_start + (min(breakeven, max_scale) / max_scale) * bar_w))
    status_col = MD["green"] if orders_per_night >= breakeven else MD["orange"]
    be_label = f"{breakeven:.1f}" if breakeven < 999 else "∞"
    status_msg = "Above store-night break-even ✓" if orders_per_night >= breakeven else "Below store-night break-even"
    svg = (
        f'<svg viewBox="0 0 960 48" xmlns="http://www.w3.org/2000/svg">'
        f'<text x="16" y="28" fill="{MD["muted"]}" font-size="9.5" class="np-mono-svg">BREAK-EVEN DENSITY GAUGE</text>'
        f'<line x1="{x_start}" y1="24" x2="{x_start + bar_w}" y2="24" stroke="{MD["border"]}" stroke-width="8" stroke-linecap="round"/>'
        f'<line x1="{x_start}" y1="24" x2="{x_act:.1f}" y2="24" stroke="{status_col}" stroke-width="8" stroke-linecap="round"/>'
        f'<line x1="{x_be:.1f}" y1="11" x2="{x_be:.1f}" y2="37" stroke="{MD["lime"]}" stroke-width="2.2"/>'
        f'<circle cx="{x_act:.1f}" cy="24" r="5.5" fill="{MD["cloud"]}" stroke="{status_col}" stroke-width="2" class="np-node-pop"/>'
        f'<text x="740" y="22" fill="{status_col}" font-size="14" class="np-hand">{orders_per_night:.1f}/nt vs BE {be_label}/nt</text>'
        f'<text x="740" y="38" fill="{MD["lime"]}" font-size="8.5" class="np-mono-svg">{status_msg}</text>'
        f'</svg>'
    )
    _render_svg_card(svg, f"Store-night density gauge: {orders_per_night:.1f} orders vs {be_label} break-even", card_cls="np-micro-card")


def render_assistant_illustration() -> None:
    """Section I: Animated research notebook, flowing DuckDB tool nodes, citations & abstention shield."""
    svg = (
        f'<svg viewBox="0 0 1120 148" xmlns="http://www.w3.org/2000/svg">'
        f'<defs>'
        f'<marker id="arrowTealI" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L8 5 L0 9 z" fill="{MD["teal"]}"/></marker>'
        f'<marker id="arrowLimeI" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1 L8 5 L0 9 z" fill="{MD["lime"]}"/></marker>'
        f'</defs>'
        f'<g transform="translate(28, 16)">'
        f'<rect x="10" y="0" width="194" height="114" rx="8" fill="{MD["slate"]}" stroke="{MD["cloud"]}" stroke-width="1.4"/>'
        f'<circle cx="10" cy="20" r="4" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<circle cx="10" cy="40" r="4" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<circle cx="10" cy="60" r="4" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<circle cx="10" cy="80" r="4" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<circle cx="10" cy="100" r="4" fill="{MD["navy"]}" stroke="{MD["cloud"]}" stroke-width="1.3"/>'
        f'<text x="26" y="22" fill="{MD["teal"]}" font-size="9.5" class="np-mono-svg">ANALYST RESEARCH BRIEF</text>'
        f'<rect x="26" y="34" width="154" height="12" rx="2" fill="{MD["lime"]}" opacity="0.28" class="np-beacon-pulse"/>'
        f'<text x="28" y="43" fill="{MD["lime"]}" font-size="9" class="np-mono-svg">No invented numbers rule</text>'
        f'<line x1="26" y1="60" x2="180" y2="60" stroke="{MD["muted"]}" stroke-width="1.1"/>'
        f'<line x1="26" y1="74" x2="164" y2="74" stroke="{MD["muted"]}" stroke-width="1.1"/>'
        f'<text x="26" y="98" fill="{MD["cloud"]}" font-size="15" class="np-hand">Every figure traced to DuckDB</text>'
        f'</g>'
        f'<path d="M236 73 L282 40" fill="none" stroke="{MD["teal"]}" stroke-width="1.8" class="np-route-flow-fast" marker-end="url(#arrowTealI)"/>'
        f'<path d="M236 73 L282 74" fill="none" stroke="{MD["lime"]}" stroke-width="1.8" class="np-route-flow" marker-end="url(#arrowLimeI)"/>'
        f'<path d="M236 73 L282 106" fill="none" stroke="{MD["teal"]}" stroke-width="1.8" class="np-route-flow-fast" marker-end="url(#arrowTealI)"/>'
        f'<g transform="translate(292, 16)">'
        f'<rect x="0" y="2" width="184" height="32" rx="6" fill="{MD["navy"]}" stroke="{MD["teal"]}" stroke-width="1.3"/>'
        f'<text x="92" y="22" text-anchor="middle" fill="{MD["cloud"]}" font-size="9.5" class="np-mono-svg">get_metric() · compare_city()</text>'
        f'<rect x="0" y="41" width="184" height="32" rx="6" fill="{MD["navy"]}" stroke="{MD["lime"]}" stroke-width="1.3"/>'
        f'<text x="92" y="61" text-anchor="middle" fill="{MD["lime"]}" font-size="9.5" class="np-mono-svg">get_experiment() · get_cost()</text>'
        f'<rect x="0" y="80" width="184" height="32" rx="6" fill="{MD["navy"]}" stroke="{MD["teal"]}" stroke-width="1.3"/>'
        f'<text x="92" y="100" text-anchor="middle" fill="{MD["cloud"]}" font-size="9.5" class="np-mono-svg">run_scenario() · summary()</text>'
        f'</g>'
        f'<path d="M484 74 L538 74" fill="none" stroke="{MD["lime"]}" stroke-width="2" class="np-route-flow-fast" marker-end="url(#arrowLimeI)"/>'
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
        f'<path d="M26 24 L42 18 L58 24 L58 42 C58 53, 42 60, 42 60 C42 60, 26 53, 26 42 Z" fill="{MD["navy"]}" stroke="{MD["orange"]}" stroke-width="1.6" class="np-beacon-pulse"/>'
        f'<line x1="34" y1="32" x2="50" y2="48" stroke="{MD["orange"]}" stroke-width="2" stroke-linecap="round"/>'
        f'<text x="72" y="34" fill="{MD["orange"]}" font-size="10" font-weight="bold" class="np-mono-svg">ABSTENTION GUARDRAIL</text>'
        f'<text x="72" y="52" fill="{MD["cloud"]}" font-size="9" class="np-mono-svg">Refuses SKUs, weather,</text>'
        f'<text x="72" y="66" fill="{MD["cloud"]}" font-size="9" class="np-mono-svg">competitors &amp; 2027 forecasts</text>'
        f'<text x="20" y="96" fill="{MD["orange"]}" font-size="15" class="np-hand">Never hallucinates missing columns</text>'
        f'</g>'
        f'</svg>'
    )
    _render_svg_card(svg, "Animated research notebook and connected analytical tool pipeline with mandatory citations and abstention shield")

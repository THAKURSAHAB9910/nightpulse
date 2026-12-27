"""NightPulse — Experimentation-Led Profitability & Operations Intelligence.

Entry point for the Streamlit multipage investigative application.
Publicly accessible without authentication; automatically bootstraps the DuckDB
warehouse from raw data (or official competition archive) on first run.
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from nightpulse.pipeline import ensure_warehouse_ready  # noqa: E402
from ui.sections.customers_and_ops import (  # noqa: E402
    render_customer_behaviour,
    render_operations_intelligence,
)
from ui.sections.experiment_and_cities import (  # noqa: E402
    render_city_opportunity_matrix,
    render_experiment_lab,
)
from ui.sections.pulse_and_economics import (  # noqa: E402
    render_economics_explorer,
    render_pulse_overview,
)
from ui.sections.simulator_evidence_ai import (  # noqa: E402
    render_ai_research_assistant,
    render_evidence_desk,
    render_nightshift_simulator,
)
from ui.illustrations import render_sidebar_dispatch_doodle  # noqa: E402
from ui.theme import inject_theme_css  # noqa: E402

st.set_page_config(
    page_title="NightPulse — The Economics of Every Delivery Hour",
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource(show_spinner="Initializing NightPulse DuckDB warehouse...")
def _bootstrap_warehouse() -> str:
    return str(ensure_warehouse_ready())


NAV_ITEMS = {
    "A. Pulse Overview": render_pulse_overview,
    "B. Economics Explorer": render_economics_explorer,
    "C. Experiment Lab": render_experiment_lab,
    "D. City Opportunity Matrix": render_city_opportunity_matrix,
    "E. Customer Behaviour": render_customer_behaviour,
    "F. Operations Intelligence": render_operations_intelligence,
    "G. NightShift Simulator": render_nightshift_simulator,
    "H. Evidence Desk": render_evidence_desk,
    "I. AI Research Assistant": render_ai_research_assistant,
}


def main() -> None:
    inject_theme_css()
    _bootstrap_warehouse()

    with st.sidebar:
        st.markdown(
            """
            <div class="np-brand">
                <div class="np-brand-title">NIGHTPULSE</div>
                <div class="np-brand-tag">The economics of every delivery hour.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        render_sidebar_dispatch_doodle()
        selected = st.radio(
            "Investigation Workspace",
            list(NAV_ITEMS.keys()),
            label_visibility="collapsed",
        )
        st.markdown("---")
        st.caption(
            "**Dataset:** Zippto Night Owl v1.1 (16 weeks: 3 Aug–22 Nov 2026 IST; Night Launch: 28 Sep 2026)\n\n"
            "**Warehouse:** DuckDB + Parquet\n\n"
            "**Author:** Vishesh Tomar (`thakursahab9910`)"
        )

    NAV_ITEMS[selected]()


if __name__ == "__main__":
    main()

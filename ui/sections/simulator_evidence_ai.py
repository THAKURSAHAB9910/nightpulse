"""Sections G (NightShift Simulator), H (Evidence Desk), and I (AI Research Assistant)."""

from __future__ import annotations

import os

import pandas as pd
import streamlit as st

from nightpulse.ai_assistant import ask_assistant
from nightpulse.config import CANONICAL_CITIES, DOCS_DIR
from nightpulse.financials import get_store_night_reconciliation
from nightpulse.pipeline import load_audit_summary
from nightpulse.questions import compute_all_12_answers
from nightpulse.simulator import (
    ScenarioConfig,
    get_observed_night_baseline,
    get_standard_scenarios,
    run_scenario,
)
from ui.charts import chart_scenario_comparison
from ui.illustrations import (
    render_assistant_illustration,
    render_evidence_illustration,
    render_simulator_breakeven_gauge,
    render_simulator_illustration,
)
from ui.theme import PALETTE, render_kpi_card, render_section_header


def render_nightshift_simulator() -> None:
    """Section G: NightShift Simulator."""
    render_section_header(
        "Section G • Interactive Scenario Engine",
        "NightShift Simulator",
        "Explore how pricing, store consolidation, rider costs, promos, and refund hygiene reshape night unit economics.",
    )
    render_simulator_illustration()

    st.markdown(
        """
        <div class="np-callout-amber">
            <strong>Assumptions vs. Observed Data:</strong> Results below are <strong>deterministic sensitivity simulations</strong>
            applied to the observed 8-week post-launch baseline (28 Sep – 22 Nov 2026). They are <strong>not predictive forecasts</strong>
            and do not model competitor reactions or long-term elasticity beyond the user-specified volume multiplier.
        </div>
        """,
        unsafe_allow_html=True,
    )

    top1, top2 = st.columns(2)
    with top1:
        city_scope = st.selectbox("Target Scope", ["All Cities", *CANONICAL_CITIES], key="sim_city")
    with top2:
        basis_choice = st.selectbox(
            "Refund Basis",
            ["primary", "1p_full_refund"],
            format_func=lambda x: "Primary: 22% Net-GMV Basis" if x == "primary" else "Sensitivity: 1P Full-Refund (−100%)",
            key="sim_basis",
        )

    base = get_observed_night_baseline(city_scope)

    with st.expander("Adjust Operational & Commercial Levers", expanded=True):
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            deliv_fee = st.slider("Delivery Fee (₹/order)", 0.0, 40.0, float(round(base["avg_delivery_fee"], 1)), 1.0, key="sim_fee")
            rider_cost = st.slider("Rider Cost (₹/order)", 34.0, 75.0, float(base["avg_rider_cost"]), 1.0, key="sim_rider")
            pkg_cost = st.slider("Packaging Cost (₹/order)", 3.0, 12.0, float(base["packaging_cost"]), 0.5, key="sim_pkg")
        with c2:
            vol_mult = st.slider("Order Volume Multiplier", 0.50, 1.80, 1.00, 0.05, key="sim_vol")
            aov_mult = st.slider("AOV Multiplier", 0.80, 1.40, 1.00, 0.05, key="sim_aov")
            disc_mult = st.slider("Promo Discount Multiplier (0 = No NIGHT15)", 0.0, 1.50, 1.00, 0.10, key="sim_disc")
        with c3:
            stores_pc = st.slider("Active Night Stores / City", 1, 4, int(base["active_stores_per_city"]), 1, key="sim_stores")
            store_cost = st.slider("Store Operating Cost (₹/night)", 1200.0, 3200.0, float(base["store_cost_per_night"]), 100.0, key="sim_scost")
            refund_pct = st.slider("Night Refund Rate (% of GMV)", 0.50, 5.00, float(round(base["refund_rate_pct"], 2)), 0.10, key="sim_ref")
        with c4:
            st.markdown("##### Observed Baseline Anchors")
            st.write(f"- Orders (8w): **{base['orders']:,}**")
            st.write(f"- Blended Fee: **₹{base['avg_delivery_fee']:.2f}**")
            st.write(f"- Avg AOV: **₹{base['aov_gross']:.2f}**")
            st.write(f"- Avg Discount: **₹{base['avg_discount']:.2f}**")
            st.write(f"- Stores / City: **{base['active_stores_per_city']}**")
            st.write(f"- Refund Rate: **{base['refund_rate_pct']:.2f}%**")

    sim_cfg = ScenarioConfig(
        name="Interactive Custom Scenario",
        city=city_scope,
        basis=basis_choice,  # type: ignore[arg-type]
        delivery_fee_inr=deliv_fee,
        rider_cost_inr=rider_cost,
        packaging_cost_inr=pkg_cost,
        store_cost_per_night_inr=store_cost,
        active_stores_per_city=stores_pc,
        volume_multiplier=vol_mult,
        aov_multiplier=aov_mult,
        discount_multiplier=disc_mult,
        refund_rate_pct=refund_pct,
    )
    res = run_scenario(sim_cfg)
    b = res["observed_baseline"]
    s = res["scenario_result"]

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Simulated CM / Order", f"₹{s['cm_per_order']:+,.2f}", f"Baseline: ₹{b['cm_per_order']:+,.2f} (Δ ₹{res['delta_cm_per_order']:+,.2f})", PALETTE["green"] if s["cm_per_order"] >= 0 else PALETTE["red"])
    with k2:
        render_kpi_card("Total 8-Week Night CM", f"₹{s['total_cm']:+,.0f}", f"Baseline: ₹{b['total_cm']:+,.0f} (Δ ₹{res['delta_total_cm']:+,.0f})", PALETTE["green"] if s["total_cm"] >= 0 else PALETTE["red"])
    with k3:
        render_kpi_card("Density vs Break-Even", f"{s['orders_per_store_night']:.1f} / {s['breakeven_orders_per_store_night']:.1f}", "Simulated vs Break-even orders/store-night", PALETTE["blue"])
    with k4:
        render_kpi_card("Fixed Store Cost (8w)", f"₹{s['fixed_store_cost']:,.0f}", f"{int(s['store_nights'])} store-nights (vs {int(b['store_nights'])})", PALETTE["teal"])

    render_simulator_breakeven_gauge(s["orders_per_store_night"], s["breakeven_orders_per_store_night"])

    st.markdown("#### Standard Strategy Benchmarks (Baseline vs. Upside Reform vs. Downside)")
    std_df = get_standard_scenarios(city=city_scope, basis=basis_choice)  # type: ignore[arg-type]
    st.plotly_chart(chart_scenario_comparison(std_df), width="stretch")
    st.dataframe(
        std_df.style.format(
            {
                "Orders": "{:,}",
                "Store-Nights": "{:,}",
                "Orders / Store-Night": "{:.1f}",
                "Net Revenue (₹)": "₹{:,.0f}",
                "Fixed Store Cost (₹)": "₹{:,.0f}",
                "Variable CM / Order (₹)": "₹{:+,.2f}",
                "Net CM / Order (₹)": "₹{:+,.2f}",
                "Total Night CM (₹)": "₹{:+,.0f}",
                "Break-Even Orders / Store-Night": "{:.1f}",
            }
        ),
        width="stretch",
        hide_index=True,
    )


def render_evidence_desk() -> None:
    """Section H: Evidence Desk."""
    render_section_header(
        "Section H • Auditability & SQL Provenance",
        "Evidence Desk",
        "Complete 12-question answer table, executable DuckDB SQL queries, cleaning reconciliation, and methodology audit.",
    )
    render_evidence_illustration()

    summary_df, records = compute_all_12_answers()
    audit = load_audit_summary()

    t_q12, t_dq, t_recon, t_docs = st.tabs(
        ["All 12 Required Answers & SQL", "Data Quality & Cleaning Funnel", "Store-Night & Refund Reconciliation", "Methodology & Lineage Docs"]
    )

    with t_q12:
        st.dataframe(summary_df, width="stretch", hide_index=True)
        qid = st.selectbox("Inspect Full SQL, Definition, Denominator & Raw Output for Question:", list(records.keys()), key="ev_qid")
        rec = records[qid]
        c_meta, c_sql = st.columns([1.0, 1.15])
        with c_meta:
            st.markdown(f"**{rec['qid']} — {rec['title']}**")
            st.success(rec["answer"])
            st.markdown(f"- **Definition:** {rec['definition']}")
            st.markdown(f"- **Denominator:** {rec['denominator']}")
            st.markdown(f"- **Filters:** {rec['filters']}")
            st.markdown(f"- **Assumptions:** {rec['assumptions']}")
            st.markdown(f"- **Interpretation:** {rec['interpretation']}")
        with c_sql:
            st.markdown("**Reproducible DuckDB SQL (`sql/02_answer_12_questions.sql`)**")
            st.code(rec["sql"], language="sql")
            st.markdown("**Live Query Result Table**")
            st.dataframe(rec["table"], width="stretch", hide_index=True)

    with t_dq:
        dq_rows = [
            {"Stage / Audit Check": "Raw orders.csv rows ingested", "Count": f"{audit['raw_rows']:,}", "Notes": "238,025 app (IST) + 102,224 legacy_pos (UTC)"},
            {"Stage / Audit Check": "Raw UTC timestamps normalized (+05:30)", "Count": f"{audit['raw_utc_rows']:,}", "Notes": "100% match with source_system='legacy_pos' and trailing 'Z'"},
            {"Stage / Audit Check": "Raw city spelling variants standardized", "Count": f"{audit['city_variants_standardized']:,}", "Notes": "13 raw spellings/trailing spaces -> 4 canonical cities; 0 unmapped"},
            {"Stage / Audit Check": "Duplicate order_id rows removed", "Count": f"{audit['duplicate_order_id_rows_removed']:,}", "Notes": f"{audit['exact_string_duplicates_removed']:,} exact + {audit['format_or_spelling_duplicates_removed']:,} cross-system/city; 0 normalized conflicts"},
            {"Stage / Audit Check": "Test records removed (is_test=True)", "Count": f"{audit['test_orders_removed_dedup']:,}", "Notes": f"{audit['test_rows_raw']:,} raw rows (order_id LIKE 'T%', customer_id='C_TEST_QA')"},
            {"Stage / Audit Check": "Refund rows linked to parent order_id", "Count": f"{audit['refunded_rows_linked']:,}", "Notes": "0 orphan refunds; exact +6h lag handled via parent order join"},
            {"Stage / Audit Check": "Cancelled orders excluded from delivered metrics", "Count": f"{audit['cancelled_orders_clean']:,}", "Notes": "Retained in clean_orders_all_status for cancellation audit"},
            {"Stage / Audit Check": "Final clean DELIVERED orders (16 weeks)", "Count": f"{audit['clean_delivered_orders_16w']:,}", "Notes": "0 orphan customer/store/rider FKs"},
        ]
        st.dataframe(pd.DataFrame(dq_rows), width="stretch", hide_index=True)

    with t_recon:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("##### Refund +6h Lag Boundary Check")
            rb = audit["refund_boundary_stats"]
            st.write(f"- Total clean refunds: **{rb['total_refunds']:,}**")
            st.write(f"- Exact timestamp lag vs parent: **{rb['min_lag_sec']}s to {rb['max_lag_sec']}s** (+6.00 hours)")
            st.write(f"- Refunds crossing night/day boundary if unlinked: **{rb['crosses_night_day']:,}**")
            st.write(f"- Refunds crossing 28 Sep launch boundary if unlinked: **{rb['crosses_launch']:,}**")
        with c2:
            st.markdown("##### Store-Night Fixed Cost Reconciliation")
            sn = audit["store_night_stats"]
            st.write(f"- Night-enabled store-nights (`16 × 56`): **{sn['total_store_nights']:,}**")
            st.write(f"- Zero-order store-nights observed: **{sn['zero_order_store_nights']}**")
            st.write(f"- Total fixed night store cost (`896 × ₹2,300`): **₹{sn['total_fixed_store_cost_inr']:,.2f}**")
            st.write(f"- Total night delivered orders covered: **{sn['total_night_orders']:,}**")
        st.dataframe(get_store_night_reconciliation(), width="stretch", hide_index=True)

    with t_docs:
        doc_choice = st.selectbox(
            "View Governance Document",
            ["METHODOLOGY.md", "DATA_QUALITY_REPORT.md", "DATA_DICTIONARY.md", "DATA_LINEAGE.md", "GENAI_EVAL_REPORT.md"],
            key="ev_doc",
        )
        doc_path = DOCS_DIR / doc_choice
        if doc_path.exists():
            st.markdown(doc_path.read_text(encoding="utf-8"))


def render_ai_research_assistant() -> None:
    """Section I: AI Research Assistant."""
    render_section_header(
        "Section I • Grounded GenAI Copilot",
        "AI Research Assistant",
        "Tool-grounded analytical assistant backed by DuckDB metrics, explicit citations, and out-of-scope abstention.",
    )
    render_assistant_illustration()

    has_key = bool(os.getenv("OPENAI_API_KEY", "").strip())
    mode_badge = (
        f"OpenAI Tool-Calling Enabled (`{os.getenv('NIGHTPULSE_OPENAI_MODEL', 'gpt-4o-mini')}` + deterministic fallback)"
        if has_key
        else "Deterministic Grounded Analytical Engine (`OPENAI_API_KEY` not configured in `.env`)"
    )
    st.info(f"**Active Engine Mode:** {mode_badge} — All numerical outputs come strictly from controlled Python/DuckDB tools.")

    quick_prompts = [
        "Why is Bengaluru more profitable than Hyderabad at night?",
        "What drives negative night contribution margin?",
        "Does free delivery generate incremental demand without day cannibalization?",
        "What happens if we restore a ₹25 delivery fee and consolidate to 2 hub stores per city?",
        "What does the data fail to establish?",
        "Which grocery SKU category had the highest night refund rate?",  # Tests abstention!
    ]

    if "ai_history" not in st.session_state:
        st.session_state.ai_history = []

    st.markdown("**Quick Investigations:**")
    btn_cols = st.columns(3)
    selected_prompt: str | None = None
    for idx, qp in enumerate(quick_prompts):
        with btn_cols[idx % 3]:
            if st.button(qp, key=f"qp_{idx}", width="stretch"):
                selected_prompt = qp

    user_q = st.chat_input("Ask an investigative question (e.g., 'Compare Mumbai and Gurugram' or test an unsupported SKU question)...")
    active_query = selected_prompt or user_q

    if active_query:
        resp = ask_assistant(active_query, use_openai_if_available=has_key)
        st.session_state.ai_history.append({"query": active_query, "response": resp})

    for item in reversed(st.session_state.ai_history):
        resp = item["response"]
        with st.container():
            st.markdown(f"**Question:** {item['query']}")
            if resp.warning:
                st.warning(resp.warning)
            if resp.abstained:
                st.error(resp.answer)
            else:
                st.markdown(resp.answer)

            c_tools, c_cites = st.columns([0.8, 1.4])
            with c_tools:
                st.caption(f"Mode: `{resp.mode}` | Tools: `{', '.join(resp.tools_called) or 'none (abstained)'}`")
            with c_cites:
                if resp.citations:
                    with st.expander("Citations (Metric, Period, Population, Source, Caveat)", expanded=False):
                        st.dataframe(pd.DataFrame(resp.citations), width="stretch", hide_index=True)
            if resp.tool_outputs:
                with st.expander("Raw Grounded Tool JSON Payload", expanded=False):
                    st.json(resp.tool_outputs)
            st.markdown("---")

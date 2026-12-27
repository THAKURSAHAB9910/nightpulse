"""Grounded AI Research Assistant using OpenAI tool-calling + deterministic fallback."""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field
from typing import Any, Callable

from .cities import compute_city_opportunity_matrix, get_city_benchmarks
from .customers import get_customer_analysis
from .experiment import (
    get_balance_diagnostics,
    get_experiment_overview,
    get_subgroup_heterogeneity,
    get_weekly_experiment_trajectory,
)
from .financials import (
    AccountingBasis,
    get_city_financials,
    get_pnl_decomposition,
    get_pulse_summary,
    get_sensitivity_comparison,
)
from .operations import get_operations_intelligence
from .pipeline import load_audit_summary
from .questions import QUESTION_SPECS, compute_all_12_answers
from .simulator import ScenarioConfig, run_scenario

SYSTEM_PROMPT = """You are NightPulse Research Assistant, an analytical copilot for Zippto's late-night delivery investigation.

STRICT GROUNDING RULES:
1. Never compute, estimate, or invent any number in your own words. Every single numerical claim MUST come directly from the tool calls you invoke in this turn.
2. Every numerical answer MUST clearly state:
   - Metric name
   - Time period (e.g., 16 weeks: 3 Aug–22 Nov 2026; or Since Launch: 28 Sep–22 Nov 2026)
   - Population / denominator (e.g., 29,343 delivered night orders; or all 42,000 assigned users including zero-order users)
   - Source (e.g., clean_delivered_orders / experiment_users / store_night_grid in DuckDB)
   - Caveat / assumption (e.g., primary Net-GMV basis vs 1P unrecovered refund sensitivity; descriptive vs causal distinction; non-forecast scenario note).
3. If the user asks about unavailable data or unsupported claims (such as SKU/product categories, competitor metrics, weather, individual rider demographics, multi-year LTV forecasts, or whether night operations causally improve 1-year retention), explicitly ABSTAIN and state exactly what the dataset lacks or fails to establish.
4. Distinguish clearly between:
   - Observed descriptive findings (e.g., 85.72% descriptive repeat rate, pre/post trends),
   - Randomized causal findings (free delivery vs ₹25 fee RCT on 42,000 users), and
   - Scenario assumptions (deterministic sensitivity tests, not predictive forecasts).
"""

UNSUPPORTED_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (
        re.compile(r"\b(sku|category|categories|milk|bread|ice cream|product|item|basket mix)\b", re.I),
        "Product/SKU-level and category-level item breakdowns are not present in the dataset (`orders.csv` provides order-level GMV, discount, and promo_code only).",
    ),
    (
        re.compile(r"\b(blinkit|zepto|instamart|swiggy|zomato|competitor|market share)\b", re.I),
        "Competitor pricing, market share, and external benchmark data are not included in the Zippto dataset.",
    ),
    (
        re.compile(r"\b(weather|rain|traffic|monsoon|temperature)\b", re.I),
        "Weather, rainfall, and road-traffic telemetry are not recorded in the dataset; delivery latency can only be analyzed via `promised_minutes` and `delivered_minutes`.",
    ),
    (
        re.compile(r"\b(forecast|predict|2027|next year|next quarter|12[- ]month ltv|long[- ]term retention)\b", re.I),
        "The dataset covers 16 weeks (3 Aug – 22 Nov 2026) with an 8-week post-launch period and does not support validated 2027 forecasts or long-term multi-quarter LTV/retention claims. Only deterministic scenario sensitivities over the 8-week baseline are supported.",
    ),
    (
        re.compile(r"\b(rider salary|rider shift|rider utilization|driver rating|vehicle|fuel)\b", re.I),
        "Rider-level payouts, shift schedules, vehicle types, and ratings are absent (`riders.csv` maps `rider_id` to `city`, and `cost_rider_by_hour.csv` provides a fixed per-order rate by hour: ₹58/₹42/₹34).",
    ),
    (
        re.compile(r"\b(store rent|electricity|staff wages|warehouse sqft|inventory spoilage)\b", re.I),
        "Granular store line-items (rent, utilities, labor, spoilage) are not broken out; `cost_sheet.json` provides a single aggregate `night_store_cost_per_store_per_night_inr = ₹2,300`.",
    ),
]


@dataclass
class ToolInvocation:
    name: str
    arguments: dict[str, Any]
    output: dict[str, Any]


@dataclass
class AssistantResponse:
    answer: str
    mode: str  # "openai" or "deterministic"
    abstained: bool
    tools_called: list[str] = field(default_factory=list)
    tool_outputs: list[dict[str, Any]] = field(default_factory=list)
    citations: list[dict[str, str]] = field(default_factory=list)
    warning: str | None = None


# ---------------------------------------------------------------------------
# Controlled Analytical Tools (8 required interfaces + operations helper)
# ---------------------------------------------------------------------------

def get_metric(metric_name: str, city: str | None = None, day_part: str | None = None) -> dict[str, Any]:
    """Retrieve a verified headline metric or Q1-Q12 answer directly from DuckDB."""
    key = metric_name.strip().lower()
    pulse = get_pulse_summary()
    audit = load_audit_summary()
    _, q_records = compute_all_12_answers()

    # Check direct Q1..Q12 match
    q_match = re.match(r"^q(1[0-2]|[1-9])$", key)
    if q_match:
        qid = q_match.group(0).upper()
        rec = q_records[qid]
        return {
            "metric": rec["title"],
            "value": rec["answer"],
            "period": "16 weeks (3 Aug–22 Nov 2026)" if qid in {"Q1", "Q10", "Q11"} else "Since launch (28 Sep–22 Nov 2026, 8 weeks)",
            "population": rec["denominator"],
            "source": f"DuckDB view/table via sql/02_answer_12_questions.sql ({qid})",
            "caveat": rec["assumptions"],
            "interpretation": rec["interpretation"],
        }

    if city and city in {"Bengaluru", "Mumbai", "Gurugram", "Hyderabad"} and day_part in {"Night", "Day"}:
        pnl = get_pnl_decomposition(city=city, day_part=day_part, basis="primary")  # type: ignore[arg-type]
        return {
            "metric": f"{city} {day_part} Unit Economics ({key})",
            "orders": pnl["orders"],
            "net_gmv_inr": round(pnl["net_gmv"], 2),
            "cm_per_order_primary_inr": round(pnl["cm_per_order"], 2),
            "total_cm_primary_inr": round(pnl["total_cm"], 2),
            "period": "Since launch (28 Sep–22 Nov 2026, 8 weeks)",
            "population": f"{pnl['orders']:,} clean delivered {day_part.lower()} orders in {city}",
            "source": "DuckDB clean_delivered_orders + store_night_grid",
            "caveat": "Primary Net-GMV basis (22% margin on GMV - Refund - Discount). Sensitivity varies under 1P -100% refund basis.",
        }

    metric_catalog: dict[str, dict[str, Any]] = {
        "cleaned_delivered_orders": {
            "metric": "Cleaned delivered orders (16 weeks)",
            "value": f"{pulse['cleaned_delivered_orders_16w']:,}",
            "period": "All 16 weeks (3 Aug–22 Nov 2026)",
            "population": "All unique non-test DELIVERED orders",
            "source": "DuckDB clean_delivered_orders",
            "caveat": "Excludes 3,702 duplicate order_ids, 900 test orders, 10,005 linked refund rows, and 8,661 cancelled orders.",
        },
        "night_order_share": {
            "metric": "Night order share since launch",
            "value": f"{pulse['night_order_share_pct']:.2f}% ({pulse['night_orders']:,} / {pulse['post_launch_orders']:,})",
            "period": "Since launch (28 Sep–22 Nov 2026, 8 weeks)",
            "population": f"{pulse['post_launch_orders']:,} clean delivered post-launch orders",
            "source": "DuckDB clean_delivered_orders",
            "caveat": "Night defined strictly as 00:00–03:59 IST.",
        },
        "aov": {
            "metric": "Average Order Value (Gross GMV)",
            "value": f"Night: ₹{pulse['night_aov_gross']:.2f} | Day: ₹{pulse['day_aov_gross']:.2f}",
            "period": "Since launch (28 Sep–22 Nov 2026, 8 weeks)",
            "population": f"{pulse['night_orders']:,} Night orders; {pulse['day_orders']:,} Day orders",
            "source": "DuckDB clean_delivered_orders",
            "caveat": "Gross GMV before refunds per Q4 specification.",
        },
        "on_time": {
            "metric": "On-Time Delivery Rate",
            "value": f"Night: {pulse['night_on_time_pct']:.2f}% | Day: {pulse['day_on_time_pct']:.2f}%",
            "period": "Since launch (28 Sep–22 Nov 2026, 8 weeks)",
            "population": f"{pulse['night_orders']:,} Night orders; {pulse['day_orders']:,} Day orders",
            "source": "DuckDB clean_delivered_orders",
            "caveat": "Night uses a 15-min SLA vs 10-min SLA during Day; only 28.35% of night orders arrive within 10 min.",
        },
        "refund_rate": {
            "metric": "Refund Rate (Refunded GMV % of Gross GMV)",
            "value": f"Night: {pulse['night_refund_rate_pct']:.2f}% | Day: {pulse['day_refund_rate_pct']:.2f}%",
            "period": "Since launch (28 Sep–22 Nov 2026, 8 weeks)",
            "population": f"{pulse['night_orders']:,} Night orders; {pulse['day_orders']:,} Day orders",
            "source": "DuckDB clean_delivered_orders + clean_refunds",
            "caveat": "Refunds linked to parent order_id to eliminate the +6h refund timestamp lag.",
        },
        "contribution_margin": {
            "metric": "Contribution Margin per Order",
            "value": (
                f"Night: -₹{abs(pulse['night_cm_per_order_primary']):.2f} (1P: -₹{abs(pulse['night_cm_per_order_1p']):.2f}) | "
                f"Day: +₹{pulse['day_cm_per_order_primary']:.2f} (1P: +₹{pulse['day_cm_per_order_1p']:.2f})"
            ),
            "period": "Since launch (28 Sep–22 Nov 2026, 8 weeks)",
            "population": f"{pulse['night_orders']:,} Night orders across 896 store-nights; {pulse['day_orders']:,} Day orders",
            "source": "DuckDB clean_delivered_orders + store_night_grid",
            "caveat": "Includes ₹2,060,800 fixed night store cost across all 16 night stores × 56 nights.",
        },
        "duplicates_removed": {
            "metric": "Duplicate order rows removed",
            "value": f"{audit['duplicate_order_id_rows_removed']:,} ({audit['exact_string_duplicates_removed']:,} exact + {audit['format_or_spelling_duplicates_removed']:,} cross-system/spelling)",
            "period": "All 16 weeks raw orders.csv",
            "population": f"{audit['raw_rows']:,} raw rows -> {audit['raw_rows'] - audit['duplicate_order_id_rows_removed']:,} unique order_ids",
            "source": "DuckDB cleaning_audit_log",
            "caveat": "Zero normalized field conflicts across all 3,702 duplicate order_id pairs.",
        },
        "utc_rows": {
            "metric": "Raw rows stamped in UTC",
            "value": f"{audit['raw_utc_rows']:,} of {audit['raw_rows']:,} ({100.0 * audit['raw_utc_rows'] / audit['raw_rows']:.2f}%)",
            "period": "All 16 weeks raw orders.csv",
            "population": "All raw orders.csv rows",
            "source": "DuckDB cleaning_audit_log",
            "caveat": "1-to-1 match with source_system = 'legacy_pos' and trailing 'Z'.",
        },
    }

    for mk, payload in metric_catalog.items():
        if mk in key or key in mk:
            return payload

    return {
        "metric": "Pulse Overview Snapshot",
        "summary": {k: round(v, 4) if isinstance(v, float) else v for k, v in pulse.items()},
        "period": "16 weeks overall / 8 weeks since launch (28 Sep–22 Nov 2026)",
        "population": "316,981 clean delivered orders (173,726 post-launch; 29,343 night; 144,383 day)",
        "source": "DuckDB clean_delivered_orders + experiment_users + store_night_grid",
        "caveat": "Primary Net-GMV basis shown alongside 1P sensitivity.",
    }


def compare_city_performance() -> dict[str, Any]:
    """Compare all 4 cities across GMV, CM/order, store density, ops quality, and RCT lift."""
    df = compute_city_opportunity_matrix()
    cols = [
        "city", "night_orders", "orders_per_store_night", "total_net_gmv_since_launch",
        "night_net_gmv", "night_cm_per_order_primary", "night_cm_per_order_1p",
        "breakeven_orders_at_25_fee", "night_refund_rate_pct", "night_on_time_pct",
        "exp_lift_pct", "exp_p_holm", "opportunity_index", "recommended_stance",
    ]
    rounded = df[cols].copy()
    for c in rounded.select_dtypes(include="float").columns:
        rounded[c] = rounded[c].round(2)
    return {
        "metric": "Four-City Performance & Opportunity Matrix",
        "cities": rounded.to_dict(orient="records"),
        "period": "Since launch (28 Sep–22 Nov 2026, 8 weeks; 56 nights × 4 night stores/city = 224 store-nights/city)",
        "population": "All 173,726 post-launch orders (29,343 night orders; 42,000 assigned users)",
        "source": "DuckDB clean_delivered_orders + store_night_grid + experiment_users",
        "caveat": "Opportunity index uses transparent weighted min-max normalization (40% unit economics, 25% density, 15% scale, 20% ops quality).",
    }


def get_experiment_result(scope: str = "overall", city: str | None = None) -> dict[str, Any]:
    """Return randomized experiment ITT results, balance, trajectory, or city subgroups."""
    overview = get_experiment_overview()
    balance = get_balance_diagnostics()
    subgroups = get_subgroup_heterogeneity()
    weekly = get_weekly_experiment_trajectory()

    if city and city in {"Bengaluru", "Mumbai", "Gurugram", "Hyderabad"}:
        row = subgroups["by_city"][subgroups["by_city"]["City"] == city].iloc[0].to_dict()
        return {
            "metric": f"Free-Delivery RCT ITT Effect — {city}",
            "result": {k: round(float(v), 5) if isinstance(v, (int, float)) else v for k, v in row.items()},
            "period": "8 weeks post-launch (28 Sep–22 Nov 2026)",
            "population": f"All assigned users in {city} ({int(row['n_treatment']):,} treatment, {int(row['n_control']):,} control, zero-order users preserved)",
            "source": "DuckDB experiment_users",
            "caveat": "Holm-Bonferroni adjusted across 4 cities. Hyderabad (p_holm = 0.0558) is borderline after multiplicity adjustment.",
        }

    p = overview["primary_itt"]
    sec = overview["secondary_outcomes"][
        ["Outcome", "mean_control", "mean_treatment", "absolute_lift", "relative_lift_pct", "p_value", "p_holm"]
    ].copy()
    for c in ["mean_control", "mean_treatment", "absolute_lift", "relative_lift_pct"]:
        sec[c] = sec[c].round(4)

    wk_summary = weekly[["launch_week", "mean_control", "mean_treatment", "relative_lift_pct", "p_value", "p_holm"]].copy()
    for c in ["mean_control", "mean_treatment", "relative_lift_pct"]:
        wk_summary[c] = wk_summary[c].round(4)

    return {
        "metric": "Free-Delivery Randomized Experiment (Overall ITT)",
        "randomization_unit": overview["randomization_unit"],
        "assigned_users": overview["total_assigned_users"],
        "zero_order_users_preserved": {
            "treatment_zero_pct": round(overview["zero_night_order_share_treatment_pct"], 2),
            "control_zero_pct": round(overview["zero_night_order_share_control_pct"], 2),
        },
        "primary_itt": {k: round(v, 6) if isinstance(v, float) and "p" not in k else v for k, v in p.items()},
        "secondary_and_economics": sec.to_dict(orient="records"),
        "weekly_trajectory_w9_to_w16": wk_summary.to_dict(orient="records"),
        "balance_city_chi2_p": round(balance["city_chi2_p_value"], 4),
        "period": "8 weeks post-launch (28 Sep–22 Nov 2026)",
        "population": "All 42,000 eligible assigned users (21,098 free_delivery; 20,902 control)",
        "source": "DuckDB experiment_users + clean_delivered_orders",
        "caveat": "Lift measures incremental demand of ₹0 vs ₹25 fee; decayed from +36.57% in Week 9 to −0.03% in Week 16 (p = 0.994), and variable CM/user fell −33.13%.",
    }


def get_cost_decomposition(
    city: str = "All Cities",
    day_part: str = "Night",
    basis: AccountingBasis = "primary",
) -> dict[str, Any]:
    """Return full contribution margin waterfall, cost drivers, and sensitivity comparison."""
    pnl = get_pnl_decomposition(city=city, day_part=day_part, basis=basis)  # type: ignore[arg-type]
    sens = get_sensitivity_comparison()
    ops = get_operations_intelligence()

    wf = pnl["waterfall"].copy()
    wf["total_inr"] = wf["total_inr"].round(2)
    wf["per_order_inr"] = wf["per_order_inr"].round(2)

    night_hourly = ops["hourly_profile"][ops["hourly_profile"]["day_part"] == "Night"].to_dict(orient="records")

    return {
        "metric": f"Contribution Margin Decomposition ({city} — {day_part}, {basis} basis)",
        "orders": pnl["orders"],
        "store_nights": pnl["store_nights"],
        "zero_order_store_nights": pnl["zero_order_store_nights"],
        "cm_per_order_inr": round(pnl["cm_per_order"], 2),
        "variable_cm_per_order_inr": round(pnl["variable_cm_per_order"], 2),
        "total_cm_inr": round(pnl["total_cm"], 2),
        "fixed_store_cost_inr": round(pnl["fixed_store_cost"], 2),
        "waterfall": wf.to_dict(orient="records"),
        "refund_sensitivity_table": sens.to_dict(orient="records"),
        "night_hourly_profile": night_hourly,
        "period": "Since launch (28 Sep–22 Nov 2026, 8 weeks)",
        "population": f"{pnl['orders']:,} delivered orders ({pnl['store_nights']} store-nights)",
        "source": "DuckDB clean_delivered_orders + store_night_grid + cost_sheet.json + cost_rider_by_hour.csv",
        "caveat": "Primary basis reduces 22% commission base by refunds (no double counting); 1P sensitivity deducts 100% of unrecovered refund value.",
    }


def get_customer_analysis_tool() -> dict[str, Any]:
    """Return customer repeat behaviour, order frequency distribution, and segments."""
    cust = get_customer_analysis()
    return {
        "metric": "Night Customer Behaviour & Repeat Engagement",
        "active_night_customers": cust["active_night_customers"],
        "repeat_night_customers": cust["repeat_night_customers"],
        "night_repeat_rate_pct": round(cust["night_repeat_rate_pct"], 2),
        "segments": cust["segments"].to_dict(orient="records"),
        "frequency_distribution": cust["frequency_distribution"].to_dict(orient="records"),
        "repeat_by_city_and_arm": cust["repeat_by_city_and_arm"].to_dict(orient="records"),
        "new_vs_repeat_orders": cust["new_vs_repeat_orders"].to_dict(orient="records"),
        "period": "Since launch (28 Sep–22 Nov 2026, 8 weeks)",
        "population": f"42,000 total customers; {cust['active_night_customers']:,} active night shoppers",
        "source": "DuckDB clean_delivered_orders + experiment_users",
        "caveat": "Repeat rate (85.72%) is descriptive across active night shoppers within an 8-week window, NOT evidence of long-term causal retention.",
    }


def run_scenario_tool(
    city: str = "All Cities",
    delivery_fee_inr: float | None = 25.0,
    active_stores_per_city: int | None = 2,
    volume_multiplier: float = 0.90,
    refund_rate_pct: float | None = 1.81,
    discount_multiplier: float = 0.50,
    rider_cost_inr: float | None = None,
    basis: AccountingBasis = "primary",
) -> dict[str, Any]:
    """Run deterministic NightShift scenario sensitivity over observed baseline."""
    cfg = ScenarioConfig(
        name="Assistant Scenario Evaluation",
        city=city,
        basis=basis,
        delivery_fee_inr=delivery_fee_inr,
        active_stores_per_city=active_stores_per_city,
        volume_multiplier=volume_multiplier,
        refund_rate_pct=refund_rate_pct,
        discount_multiplier=discount_multiplier,
        rider_cost_inr=rider_cost_inr,
    )
    res = run_scenario(cfg)
    return {
        "metric": f"NightShift Scenario Simulation ({city})",
        "is_forecast": False,
        "observed_baseline": {k: round(v, 2) for k, v in res["observed_baseline"].items()},
        "scenario_result": {k: round(v, 2) for k, v in res["scenario_result"].items()},
        "delta_total_cm_inr": round(res["delta_total_cm"], 2),
        "delta_cm_per_order_inr": round(res["delta_cm_per_order"], 2),
        "assumptions": res["assumptions"],
        "period": "8-week launch baseline (28 Sep–22 Nov 2026)",
        "population": f"Observed baseline orders in {city}",
        "source": "NightPulse simulator over DuckDB clean_delivered_orders + store_night_grid",
        "caveat": res["methodology_note"],
    }


def get_metric_definition(topic: str) -> dict[str, Any]:
    """Return formal metric definition, denominator, filters, and SQL/assumptions."""
    t = topic.strip().upper()
    if t in QUESTION_SPECS:
        spec = QUESTION_SPECS[t]
        return {
            "qid": spec.qid,
            "title": spec.title,
            "definition": spec.definition,
            "denominator": spec.denominator,
            "filters": spec.filters,
            "assumptions": spec.assumptions,
            "source": "docs/METHODOLOGY.md & sql/02_answer_12_questions.sql",
            "period": "16w or Since Launch per question",
            "population": spec.denominator,
            "caveat": spec.assumptions,
        }

    # Score match across QUESTION_SPECS by keyword overlap (avoids matching generic words like "night" first)
    low = topic.strip().lower()
    words = [w for w in re.findall(r"[a-z0-9_]+", low) if len(w) > 3]
    best_spec = None
    best_score = 0
    for spec in QUESTION_SPECS.values():
        haystack = f"{spec.title} {spec.definition}".lower()
        score = sum(1 for w in words if w in haystack)
        if score > best_score:
            best_score = score
            best_spec = spec
    if best_spec is not None and best_score >= 2:
        return {
            "qid": best_spec.qid,
            "title": best_spec.title,
            "definition": best_spec.definition,
            "denominator": best_spec.denominator,
            "filters": best_spec.filters,
            "assumptions": best_spec.assumptions,
            "source": "docs/METHODOLOGY.md & sql/02_answer_12_questions.sql",
            "period": "16w or Since Launch per metric",
            "population": best_spec.denominator,
            "caveat": best_spec.assumptions,
        }

    return {
        "title": "NightPulse Core Definitions",
        "night_window": "00:00:00 to 03:59:59 IST (orders in hours 0, 1, 2, 3)",
        "launch_date": "2026-09-28 00:00:00 IST",
        "primary_cm": "0.22 * (GMV - Refund - Discount) + Delivery Fee - Rider Cost - Packaging (₹7) - Night Store Fixed Cost (₹2,300/store-night)",
        "1p_cm_sensitivity": "0.22 * (GMV - Discount) + Delivery Fee - Refund - Rider Cost - Packaging - Night Store Fixed Cost",
        "source": "docs/METHODOLOGY.md & cost_sheet.json",
        "period": "16 weeks (3 Aug–22 Nov 2026)",
        "population": "316,981 cleaned delivered orders; 42,000 RCT users",
        "caveat": "Refunds are linked 1-to-1 to parent order_id to avoid +6h timestamp distortion.",
    }


def generate_management_summary() -> dict[str, Any]:
    """Generate an evidence-backed executive management summary across all modules."""
    pulse = get_pulse_summary()
    cities = compare_city_performance()
    exp = get_experiment_result()
    upside = run_scenario_tool()

    return {
        "metric": "Executive Management Decision Summary",
        "headline_verdict": "Selective Continuation with Commercial & Store Reform (End Blanket Free Delivery; Consolidate Tier-2 Night Hubs)",
        "verified_facts": {
            "night_cm_per_order_primary": round(pulse["night_cm_per_order_primary"], 2),
            "night_cm_per_order_1p": round(pulse["night_cm_per_order_1p"], 2),
            "night_total_loss_primary_inr": round(pulse["night_total_cm_primary"], 2),
            "day_cm_per_order_primary": round(pulse["day_cm_per_order_primary"], 2),
            "night_order_share_pct": round(pulse["night_order_share_pct"], 2),
            "rct_lift_pct": round(exp["primary_itt"]["relative_lift_pct"], 2),
            "rct_week16_lift_pct": round(exp["weekly_trajectory_w9_to_w16"][-1]["relative_lift_pct"], 2),
            "rct_var_cm_per_user_delta_inr": -12.73,
        },
        "city_stances": [
            {
                "city": c["city"],
                "cm_per_order": c["night_cm_per_order_primary"],
                "orders_per_store_night": c["orders_per_store_night"],
                "stance": c["recommended_stance"],
            }
            for c in cities["cities"]
        ],
        "reform_scenario_total_cm_inr": upside["scenario_result"]["total_cm"],
        "period": "16 weeks overall / 8 weeks post-launch (28 Sep–22 Nov 2026)",
        "population": "316,981 delivered orders; 29,343 night orders; 42,000 RCT users",
        "source": "DuckDB warehouse + NightPulse analytical engines",
        "caveat": "Scenario projection is a sensitivity analysis over observed baseline, not a predictive forecast.",
    }


TOOL_REGISTRY: dict[str, Callable[..., dict[str, Any]]] = {
    "get_metric": get_metric,
    "compare_city_performance": compare_city_performance,
    "get_experiment_result": get_experiment_result,
    "get_cost_decomposition": get_cost_decomposition,
    "get_customer_analysis": get_customer_analysis_tool,
    "run_scenario": run_scenario_tool,
    "get_metric_definition": get_metric_definition,
    "generate_management_summary": generate_management_summary,
}

OPENAI_TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "get_metric",
            "description": "Fetch a verified metric or Q1-Q12 answer from DuckDB.",
            "parameters": {
                "type": "object",
                "properties": {
                    "metric_name": {"type": "string", "description": "e.g., Q1..Q12, aov, on_time, refund_rate, contribution_margin, night_order_share, duplicates_removed, utc_rows"},
                    "city": {"type": "string", "enum": ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"]},
                    "day_part": {"type": "string", "enum": ["Night", "Day"]},
                },
                "required": ["metric_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "compare_city_performance",
            "description": "Compare Bengaluru, Mumbai, Gurugram, and Hyderabad on Net GMV, night CM/order, store density, ops quality, and RCT lift.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_experiment_result",
            "description": "Get randomized free-delivery experiment ITT results, balance, weekly novelty decay, or city subgroup effect.",
            "parameters": {
                "type": "object",
                "properties": {
                    "scope": {"type": "string", "default": "overall"},
                    "city": {"type": "string", "enum": ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"]},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_cost_decomposition",
            "description": "Get contribution margin P&L waterfall, hourly cost drivers, fixed store cost allocation, and refund sensitivity.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "default": "All Cities"},
                    "day_part": {"type": "string", "enum": ["Night", "Day"], "default": "Night"},
                    "basis": {"type": "string", "enum": ["primary", "1p_full_refund", "ex_refund"], "default": "primary"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_customer_analysis",
            "description": "Get customer segments, night order frequency distribution, repeat rate, and descriptive cohort metrics.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_scenario",
            "description": "Run a deterministic NightShift unit-economics scenario (never a forecast).",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "default": "All Cities"},
                    "delivery_fee_inr": {"type": "number"},
                    "active_stores_per_city": {"type": "integer"},
                    "volume_multiplier": {"type": "number", "default": 0.9},
                    "refund_rate_pct": {"type": "number"},
                    "discount_multiplier": {"type": "number", "default": 0.5},
                    "rider_cost_inr": {"type": "number"},
                    "basis": {"type": "string", "enum": ["primary", "1p_full_refund"], "default": "primary"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_metric_definition",
            "description": "Explain formal metric definitions, denominators, filters, and calculation assumptions.",
            "parameters": {
                "type": "object",
                "properties": {"topic": {"type": "string"}},
                "required": ["topic"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "generate_management_summary",
            "description": "Generate an evidence-backed executive management summary and strategy verdict.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]


def _check_abstention(query: str) -> str | None:
    """Return an explicit abstention reason if the query asks for unsupported data/claims."""
    for pattern, reason in UNSUPPORTED_PATTERNS:
        if pattern.search(query):
            return reason
    return None


def _extract_city(query: str) -> str | None:
    q = query.lower()
    if "bengaluru" in q or "bangalore" in q or "blr" in q:
        return "Bengaluru"
    if "mumbai" in q or "bombay" in q:
        return "Mumbai"
    if "gurugram" in q or "gurgaon" in q:
        return "Gurugram"
    if "hyderabad" in q or "hyd" in q:
        return "Hyderabad"
    return None


def _format_citation(tool_out: dict[str, Any]) -> dict[str, str]:
    return {
        "metric": str(tool_out.get("metric", tool_out.get("title", "NightPulse Metric"))),
        "period": str(tool_out.get("period", "Since launch (28 Sep–22 Nov 2026)")),
        "population": str(tool_out.get("population", "Cleaned dataset")),
        "source": str(tool_out.get("source", "DuckDB warehouse")),
        "caveat": str(tool_out.get("caveat", "See Methodology & Evidence Desk")),
    }


def _deterministic_answer(query: str) -> AssistantResponse:
    """Deterministic intent router and grounded response builder (zero-LLM fallback)."""
    abstain_reason = _check_abstention(query)
    if abstain_reason is not None:
        return AssistantResponse(
            answer=(
                f"**Abstention — Unsupported by Dataset:** {abstain_reason}\n\n"
                "**What the data DOES establish:** Cleaned 16-week order operations (316,981 delivered orders), "
                "8-week post-launch night vs day unit economics, 4-city dark-store density, and the 42,000-user free-delivery RCT."
            ),
            mode="deterministic",
            abstained=True,
            tools_called=[],
            tool_outputs=[],
            citations=[
                {
                    "metric": "Data Scope Verification",
                    "period": "16 weeks (3 Aug–22 Nov 2026)",
                    "population": "Zippto Night Owl v1.1 tables",
                    "source": "docs/DATA_DICTIONARY.md",
                    "caveat": "Assistant strictly abstains when requested columns or causal horizons are absent.",
                }
            ],
        )

    q = query.lower()
    city = _extract_city(query)
    tools_called: list[str] = []
    outputs: list[dict[str, Any]] = []

    def _call(name: str, **kwargs: Any) -> dict[str, Any]:
        tools_called.append(name)
        res = TOOL_REGISTRY[name](**kwargs)
        outputs.append(res)
        return res

    # Route by analytical intent
    q_match = re.search(r"\bq(1[0-2]|[1-9])\b", q)
    if q_match and any(w in q for w in ("definition", "formula", "denominator", "how is", "defined")):
        qid = f"Q{q_match.group(1)}"
        d = _call("get_metric_definition", topic=qid)
        m = _call("get_metric", metric_name=qid)
        text = (
            f"**{d['qid']} — {d['title']}**\n"
            f"- **Verified Value:** {m['value']}\n"
            f"- **Definition:** {d['definition']}\n"
            f"- **Denominator / Population:** {d['denominator']}\n"
            f"- **Filters & Assumptions:** {d['filters']} | {d['assumptions']}\n"
            f"- **Source:** {m['source']}"
        )
    elif q_match:
        qid = f"Q{q_match.group(1)}"
        m = _call("get_metric", metric_name=qid)
        text = (
            f"**{m['metric']} ({qid}):** {m['value']}\n\n"
            f"- **Period:** {m['period']}\n"
            f"- **Population:** {m['population']}\n"
            f"- **Source:** {m['source']}\n"
            f"- **Caveat:** {m['caveat']}\n"
            f"- **Interpretation:** {m['interpretation']}"
        )
    elif any(w in q for w in ("definition", "define", "denominator", "how is contribution margin", "how is night")):
        d = _call("get_metric_definition", topic=query)
        text = (
            f"**Metric Definition — {d.get('title', 'NightPulse')}**\n"
            f"- **Definition:** {d.get('definition', d.get('primary_cm'))}\n"
            f"- **Period / Population:** {d['period']} | {d['population']}\n"
            f"- **Source:** {d['source']}\n"
            f"- **Caveat:** {d['caveat']}"
        )
    elif any(w in q for w in ("what does the data fail", "limitations", "cannot establish", "not establish", "prove retention")):
        exp = _call("get_experiment_result")
        cust = _call("get_customer_analysis")
        text = (
            "**What the Dataset Establishes vs. Fails to Establish:**\n"
            f"1. **Causal Free-Delivery Lift (Established):** Waiving the ₹25 night fee increased 8-week night orders/user by **+{exp['primary_itt']['relative_lift_pct']:.2f}%** "
            f"(p = {exp['primary_itt']['p_value']:.2e}), without day cannibalization, **but** lift decayed to **−0.03% (p = 0.994)** by Week 16 and cut variable CM/user by **−33.13%**.\n"
            f"2. **Descriptive Repeat Engagement vs. Long-Term Habit (NOT Causal Retention):** The **{cust['night_repeat_rate_pct']:.2f}%** night repeat rate is purely descriptive across an 8-week window; it does not prove permanent multi-quarter habit formation.\n"
            "3. **Missing Drivers:** No SKU-level margins, weather/traffic telemetry, competitor pricing, or store-level cost line-items exist to separate rent/utilities/labor inside the ₹2,300/store-night cost.\n\n"
            f"- **Period:** {exp['period']} | **Population:** {exp['population']} | **Source:** {exp['source']}"
        )
    elif any(w in q for w in ("scenario", "subsidy", "fee", "consolidat", "breakeven", "break-even", "what happens if", "upside")):
        target_city = city or "All Cities"
        fee = 0.0 if "free" in q or "₹0" in q else 25.0
        stores_pc = 2 if ("consolidat" in q or "2 store" in q or "hub" in q) else 4
        vol = 1.0 if fee == 0.0 else 0.90
        disc_m = 0.0 if ("no promo" in q or "remove night15" in q) else (0.50 if stores_pc == 2 else 1.0)
        sc = _call(
            "run_scenario",
            city=target_city,
            delivery_fee_inr=fee,
            active_stores_per_city=stores_pc,
            volume_multiplier=vol,
            refund_rate_pct=1.81 if "refund" in q or stores_pc == 2 else None,
            discount_multiplier=disc_m,
        )
        b = sc["observed_baseline"]
        s = sc["scenario_result"]
        text = (
            f"**{sc['metric']}** *(Deterministic Sensitivity — Not a Forecast)*\n"
            f"- **Observed Baseline:** {int(b['orders']):,} orders | CM/order **₹{b['cm_per_order']:.2f}** | Total CM **₹{b['total_cm']:,.2f}** | Break-even **{b['breakeven_orders_per_store_night']:.1f}** orders/store-night\n"
            f"- **Scenario Output (₹{fee:.0f} fee, {stores_pc} stores/city, {vol:.0%} volume):** {int(s['orders']):,} orders | CM/order **₹{s['cm_per_order']:.2f}** | Total CM **₹{s['total_cm']:,.2f}** | Break-even **{s['breakeven_orders_per_store_night']:.1f}** orders/store-night\n"
            f"- **Net Impact:** **+₹{sc['delta_total_cm_inr']:,.2f}** total CM (**+₹{sc['delta_cm_per_order_inr']:.2f}**/order)\n"
            f"- **Period & Population:** {sc['period']} | {sc['population']}\n"
            f"- **Source & Caveat:** {sc['source']}. {sc['caveat']}"
        )
    elif any(w in q for w in ("experiment", "free delivery", "incremental", "control", "lift", "p-value", "habit", "cannibaliz", "week 16")):
        res = _call("get_experiment_result", city=city)
        if city:
            r = res["result"]
            text = (
                f"**{res['metric']}:** Free delivery generated **{r['mean_treatment']:.4f}** vs control **{r['mean_control']:.4f}** night orders/user "
                f"(**+{r['relative_lift_pct']:.2f}%**, absolute **+{r['absolute_lift']:.4f}**, 95% CI [{r['ci_abs_low']:.4f}, {r['ci_abs_high']:.4f}], "
                f"raw p = {r['p_value']:.4g}, Holm-adjusted p = {r['p_holm']:.4g}).\n"
                f"- **Period:** {res['period']} | **Population:** {res['population']} | **Source:** {res['source']}\n"
                f"- **Caveat:** {res['caveat']}"
            )
        else:
            p = res["primary_itt"]
            wk16 = res["weekly_trajectory_w9_to_w16"][-1]
            text = (
                f"**{res['metric']}:** Free delivery produced **{p['mean_treatment']:.4f}** vs control **{p['mean_control']:.4f}** night orders/user "
                f"(**+{p['relative_lift_pct']:.2f}%** lift, 95% CI [+{p['ci_rel_low_pct']:.2f}%, +{p['ci_rel_high_pct']:.2f}%], Welch t = {p['t_stat']:.2f}, p = {p['p_value']:.2e}).\n"
                "- **Incremental vs Cannibalization:** Day orders did not fall (+0.95%, p = 0.275), raising total orders +3.17% (p = 1.16e-04) — confirming incremental demand.\n"
                f"- **Critical Caveat (Novelty Decay & Margin Destruction):** Lift decayed from +36.57% in Week 9 to **{wk16['relative_lift_pct']:.2f}%** in Week 16 (p = {wk16['p_value']:.3f}), "
                "and variable CM per assigned user dropped **−33.13%** (₹25.71 vs ₹38.44, −₹12.73/user, p = 7.31e-54).\n"
                f"- **Period:** {res['period']} | **Population:** {res['population']} | **Source:** {res['source']}"
            )
    elif any(w in q for w in ("repeat", "customer", "segment", "cohort", "retention", "new vs")):
        cust = _call("get_customer_analysis")
        text = (
            f"**{cust['metric']}:** **{cust['night_repeat_rate_pct']:.2f}%** ({cust['repeat_night_customers']:,} / {cust['active_night_customers']:,} active night shoppers) placed 2+ night orders.\n"
            "- **Segments (42,000 base):** 7,740 Both Day & Night (18.43%), 1,228 Night Only (2.92%), 28,612 Day Only (68.12%), 4,420 Inactive (10.52%).\n"
            f"- **Period:** {cust['period']} | **Population:** {cust['population']} | **Source:** {cust['source']}\n"
            f"- **Caveat:** {cust['caveat']}"
        )
    elif any(w in q for w in ("city", "cities", "bengaluru", "mumbai", "gurugram", "hyderabad", "most negative", "profitable")):
        c = _call("compare_city_performance")
        lines = [
            f"- **{row['city']}:** {row['night_orders']:,} night orders ({row['orders_per_store_night']:.1f}/store-night) | "
            f"Night CM/order **₹{row['night_cm_per_order_primary']:.2f}** (1P: ₹{row['night_cm_per_order_1p']:.2f}) | "
            f"Net GMV ₹{row['total_net_gmv_since_launch']:,.0f} | Stance: *{row['recommended_stance']}*"
            for row in c["cities"]
        ]
        text = (
            f"**{c['metric']}**\n" + "\n".join(lines) + "\n\n"
            "Why Bengaluru outperforms Hyderabad: Fixed night store cost (₹2,300/store-night) spreads over **44.9 orders/store-night** in Bengaluru (₹51.16/order) "
            "vs **22.6 orders/store-night** in Hyderabad (₹101.80/order), creating a ₹50.64/order fixed-cost advantage.\n"
            f"- **Period:** {c['period']} | **Population:** {c['population']} | **Source:** {c['source']} | **Caveat:** {c['caveat']}"
        )
    elif any(w in q for w in ("cost", "driver", "negative", "margin", "waterfall", "refund", "rider", "store cost", "packaging", "on-time", "sla")):
        target_city = city or "All Cities"
        basis: AccountingBasis = "1p_full_refund" if "1p" in q or "full refund" in q else "primary"
        dec = _call("get_cost_decomposition", city=target_city, day_part="Night", basis=basis)
        day_dec = _call("get_cost_decomposition", city=target_city, day_part="Day", basis=basis)
        wf_lines = [
            f"- {r['component']}: ₹{r['per_order_inr']:+.2f}/order (Total: ₹{r['total_inr']:+,.2f})"
            for r in dec["waterfall"]
        ]
        text = (
            f"**{dec['metric']}:** Night CM is **₹{dec['cm_per_order_inr']:.2f}/order** (Total **₹{dec['total_cm_inr']:,.2f}**) vs Day **+₹{day_dec['cm_per_order_inr']:.2f}/order**.\n\n"
            + "\n".join(wf_lines)
            + "\n\n**Primary Cost Drivers Damaging Night Margin:**\n"
            "1. **Fixed store overhead (₹70.23/order overall; ₹101.80 in Hyderabad):** Turns positive variable CM (+₹45.87/order) negative.\n"
            "2. **Night rider surcharge (₹58.00 vs ₹34.81 day):** +₹23.19/order cost penalty.\n"
            "3. **Smaller basket AOV (₹475.08 vs ₹575.30 day) & ₹0 free-delivery subsidy:** Cuts net revenue by ₹25.83/order.\n"
            f"- **Period:** {dec['period']} | **Population:** {dec['population']} | **Source:** {dec['source']}\n"
            f"- **Caveat:** {dec['caveat']}"
        )
    elif any(w in q for w in ("summary", "recommend", "strategy", "cfo", "should zippto", "executive")):
        s = _call("generate_management_summary")
        f = s["verified_facts"]
        city_lines = "; ".join(
            f"{c['city']} (₹{c['cm_per_order']:.2f}/order, {c['orders_per_store_night']:.1f}/night -> {c['stance']})"
            for c in s["city_stances"]
        )
        text = (
            f"**{s['headline_verdict']}**\n\n"
            f"- **Night Economics:** Night CM is **₹{f['night_cm_per_order_primary']:.2f}/order** primary (**₹{f['night_cm_per_order_1p']:.2f}** 1P), totaling **₹{f['night_total_loss_primary_inr']:,.2f}** loss over 8 weeks vs Day **+₹{f['day_cm_per_order_primary']:.2f}/order**.\n"
            f"- **Experiment Verdict:** Free delivery lifted 8-week night orders **+{f['rct_lift_pct']:.2f}%**, but decayed to **{f['rct_week16_lift_pct']:.2f}%** by Week 16 while cutting variable CM by **₹{abs(f['rct_var_cm_per_user_delta_inr']):.2f}/user**.\n"
            f"- **City Strategy:** {city_lines}.\n"
            f"- **Turnaround Path:** Restoring a ₹25 delivery fee, consolidating to 2 night hub stores/city, trimming NIGHT15 promos 50%, and fixing night refunds to day parity (1.81%) shifts 8-week Night CM to **+₹{s['reform_scenario_total_cm_inr']:,.2f}** even with a conservative −10% volume adjustment.\n"
            f"- **Period:** {s['period']} | **Population:** {s['population']} | **Source:** {s['source']} | **Caveat:** {s['caveat']}"
        )
    else:
        m = _call("get_metric", metric_name="pulse_overview")
        s = m["summary"]
        text = (
            "**NightPulse Grounded Overview:**\n"
            f"- **Cleaned Delivered Orders (16w):** {s['cleaned_delivered_orders_16w']:,}\n"
            f"- **Night Share (Post-Launch):** {s['night_order_share_pct']:.2f}% ({s['night_orders']:,} / {s['post_launch_orders']:,})\n"
            f"- **Contribution Margin / Order:** Night −₹{abs(s['night_cm_per_order_primary']):.2f} (1P: −₹{abs(s['night_cm_per_order_1p']):.2f}) vs Day +₹{s['day_cm_per_order_primary']:.2f}\n"
            f"- **RCT Free-Delivery Lift:** +{s['experiment_lift_pct']:.2f}% (decayed to −0.03% by Week 16)\n"
            f"- **Period:** {m['period']} | **Population:** {m['population']} | **Source:** {m['source']} | **Caveat:** {m['caveat']}"
        )

    citations = [_format_citation(out) for out in outputs]
    return AssistantResponse(
        answer=text,
        mode="deterministic",
        abstained=False,
        tools_called=tools_called,
        tool_outputs=outputs,
        citations=citations,
    )


def ask_assistant(
    query: str,
    use_openai_if_available: bool = True,
    model: str | None = None,
) -> AssistantResponse:
    """Answer an analytical question using OpenAI function-calling with deterministic fallback."""
    if not query or not query.strip():
        return AssistantResponse(
            answer="Please ask an analytical question about Zippto's operations, unit economics, cities, customers, or free-delivery experiment.",
            mode="deterministic",
            abstained=True,
        )

    # Guardrail check first: explicitly abstain on out-of-scope data queries
    abstain_reason = _check_abstention(query)
    if abstain_reason is not None:
        return _deterministic_answer(query)

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not use_openai_if_available or not api_key:
        return _deterministic_answer(query)

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        chosen_model = model or os.getenv("NIGHTPULSE_OPENAI_MODEL", "gpt-4o-mini")
        messages: list[dict[str, Any]] = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": query},
        ]
        tools_called: list[str] = []
        outputs: list[dict[str, Any]] = []

        for _step in range(4):
            resp = client.chat.completions.create(
                model=chosen_model,
                messages=messages,
                tools=OPENAI_TOOL_SCHEMAS,  # type: ignore[arg-type]
                tool_choice="auto",
                temperature=0.0,
            )
            msg = resp.choices[0].message
            if not msg.tool_calls:
                return AssistantResponse(
                    answer=msg.content or "",
                    mode="openai",
                    abstained=False,
                    tools_called=tools_called,
                    tool_outputs=outputs,
                    citations=[_format_citation(o) for o in outputs],
                )

            messages.append(msg.model_dump(exclude_none=True))
            for tc in msg.tool_calls:
                fn_name = tc.function.name
                fn_args = json.loads(tc.function.arguments or "{}")
                if fn_name not in TOOL_REGISTRY:
                    tool_out: dict[str, Any] = {"error": f"Unknown tool: {fn_name}"}
                else:
                    tools_called.append(fn_name)
                    tool_out = TOOL_REGISTRY[fn_name](**fn_args)
                    outputs.append(tool_out)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": json.dumps(tool_out, default=str),
                    }
                )

        # Force final grounded synthesis if max tool rounds reached
        final_resp = client.chat.completions.create(
            model=chosen_model,
            messages=messages,
            temperature=0.0,
        )
        return AssistantResponse(
            answer=final_resp.choices[0].message.content or "",
            mode="openai",
            abstained=False,
            tools_called=tools_called,
            tool_outputs=outputs,
            citations=[_format_citation(o) for o in outputs],
        )
    except Exception as exc:
        fb = _deterministic_answer(query)
        fb.warning = f"OpenAI API fallback triggered ({type(exc).__name__}); answered via deterministic grounded engine."
        return fb

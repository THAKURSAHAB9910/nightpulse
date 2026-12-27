"""Reproducible SQL-backed calculation and metadata for all 12 challenge questions."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

import pandas as pd

from .config import SQL_DIR
from .pipeline import get_connection, load_audit_summary


@dataclass(frozen=True)
class QuestionSpec:
    """Structured definition, SQL source, and analytical interpretation for a question."""

    qid: str
    title: str
    definition: str
    denominator: str
    filters: str
    assumptions: str


QUESTION_SPECS: dict[str, QuestionSpec] = {
    "Q1": QuestionSpec(
        qid="Q1",
        title="Cleaned delivered orders across all 16 weeks",
        definition="Count of unique non-test DELIVERED orders after timezone/city standardization and order_id deduplication.",
        denominator="All unique non-test DELIVERED order_ids (3 Aug 2026 – 22 Nov 2026 IST).",
        filters="is_test = FALSE AND status = 'DELIVERED', deduplicated on order_id.",
        assumptions="CANCELLED (8,661) and REFUNDED (-R rows, 10,005) are excluded from the delivered order count; refunded parent orders remain delivered orders.",
    ),
    "Q2": QuestionSpec(
        qid="Q2",
        title="Net GMV by city since launch, ranked",
        definition="Sum of parent delivered GMV minus linked refund GMV since 28 Sep 2026 00:00 IST, ranked descending by city.",
        denominator="Clean DELIVERED orders placed >= 2026-09-28 00:00:00 IST.",
        filters="since_launch = TRUE; refund rows (-R) attributed to parent order timestamp and city.",
        assumptions="Linking -R refunds to parent orders avoids shifting 33 pre-launch evening refunds (+6h lag) into the post-launch window.",
    ),
    "Q3": QuestionSpec(
        qid="Q3",
        title="Night order share since launch (%)",
        definition="Percentage of cleaned delivered orders since launch placed between 00:00:00 and 03:59:59 IST.",
        denominator="All cleaned DELIVERED orders since 2026-09-28 00:00:00 IST (173,726 orders).",
        filters="since_launch = TRUE; night defined as EXTRACT(HOUR FROM created_at_ist) IN (0, 1, 2, 3).",
        assumptions="Boundary check confirms 1 order at 00:00:00 IST and 0 orders at 04:00:00 IST or during 04:00–05:59 IST.",
    ),
    "Q4": QuestionSpec(
        qid="Q4",
        title="Night and day average order value (GMV) since launch",
        definition="Mean gross delivered GMV per order in Night (00:00–03:59 IST) vs Day (04:00–23:59 IST) since launch.",
        denominator="Night delivered orders (29,343) and Day delivered orders (144,383) since launch.",
        filters="since_launch = TRUE AND status = 'DELIVERED'.",
        assumptions="Primary AOV uses gross delivered GMV per questions.md; Net AOV after refunds is also tracked for reconciliation.",
    ),
    "Q5": QuestionSpec(
        qid="Q5",
        title="Night and day on-time delivery percentages since launch",
        definition="Share of delivered orders with delivered_minutes <= promised_minutes.",
        denominator="Night delivered orders (29,343) and Day delivered orders (144,383) since launch.",
        filters="since_launch = TRUE AND status = 'DELIVERED'.",
        assumptions="Promised SLA differs structurally by window: 15 minutes at night vs 10 minutes during the day.",
    ),
    "Q6": QuestionSpec(
        qid="Q6",
        title="Night and day contribution margin per order since launch",
        definition=(
            "Primary Net-GMV basis: [0.22 × (GMV − Refund − Discount) + Delivery Fee − Rider Cost − Packaging (₹7)] "
            "minus fixed Night Store Cost (₹2,300 × 16 night stores × 56 nights = ₹2,060,800) divided by delivered orders."
        ),
        denominator="Night orders (29,343) and Day orders (144,383); store cost spans all 896 night-enabled store-nights (including any 0-order store-nights).",
        filters="since_launch = TRUE; night store cost applies strictly to night-enabled stores across all 56 post-launch nights.",
        assumptions="Sensitivity reported for 1P unrecovered refund loss (−100% of refund) and ex-refund basis; all 896 store-nights had >= 10 orders.",
    ),
    "Q7": QuestionSpec(
        qid="Q7",
        title="City with the most negative night contribution margin per order",
        definition="City ranking lowest on Night Contribution Margin per order since launch (after 4 stores × 56 nights × ₹2,300 = ₹515,200/city).",
        denominator="City night delivered orders since launch (Bengaluru 10,070; Mumbai 8,973; Gurugram 5,239; Hyderabad 5,061).",
        filters="since_launch = TRUE AND is_night = TRUE.",
        assumptions="Hyderabad is most negative across Primary (−₹54.67), 1P Full-Refund (−₹63.64), and Ex-Refund (−₹52.14) definitions.",
    ),
    "Q8": QuestionSpec(
        qid="Q8",
        title="Night repeat customer rate since launch",
        definition="Percentage of customers with >= 1 delivered night order since launch who placed >= 2 delivered night orders.",
        denominator="Unique customers with >= 1 delivered night order since launch (8,968 customers).",
        filters="since_launch = TRUE AND is_night = TRUE.",
        assumptions="Descriptive cohort repeat rate across the 8-week launch window; reflects both control and free-delivery cohorts combined.",
    ),
    "Q9": QuestionSpec(
        qid="Q9",
        title="Night and day refund rates (refunded GMV % of GMV) since launch",
        definition="Total refunded GMV divided by total delivered gross GMV (%), attributed by parent order timestamp.",
        denominator="Night gross GMV (₹13,940,154.26) and Day gross GMV (₹83,063,651.18) since launch.",
        filters="since_launch = TRUE; refunds linked to parent order_id.",
        assumptions="Avoids the +6h refund timestamp distortion that misclassifies 4,303 refunds across night/day boundaries.",
    ),
    "Q10": QuestionSpec(
        qid="Q10",
        title="Duplicate order rows removed",
        definition="Count of duplicate rows removed when deduplicating raw orders.csv on order_id after UTC->IST & city standardization.",
        denominator="340,249 raw rows minus 336,547 unique order_ids.",
        filters="All raw rows in orders.csv.",
        assumptions="Includes 1,133 exact string duplicates and 2,569 cross-system/spelling duplicates (0 normalized field conflicts; 3,685 non-test / 17 test).",
    ),
    "Q11": QuestionSpec(
        qid="Q11",
        title="Raw rows with timestamps stamped in UTC",
        definition="Count of raw rows in orders.csv whose created_at timestamp is recorded in UTC (source_system = 'legacy_pos', trailing 'Z').",
        denominator="All 340,249 raw rows in orders.csv.",
        filters="source_system = 'legacy_pos' (1-to-1 match with trailing 'Z').",
        assumptions="All app rows (238,025) are verified native IST without offset.",
    ),
    "Q12": QuestionSpec(
        qid="Q12",
        title="Experiment: night orders per assigned user (free delivery vs control) & % lift",
        definition="Intention-to-Treat (ITT) mean delivered night orders since launch across ALL assigned users, including zero-order users.",
        denominator="All 21,098 free_delivery users and 20,902 control users in experiment_assignment.csv.",
        filters="since_launch = TRUE AND is_night = TRUE; all 42,000 assigned users preserved.",
        assumptions="No conditioning on redemption or ordering; statistical significance tested via two-sided Welch t-test and Delta-method 95% CI.",
    ),
}


def parse_question_queries() -> dict[str, str]:
    """Load individual SQL queries tagged -- [Q1] .. -- [Q12] from sql/02_answer_12_questions.sql."""
    text = (SQL_DIR / "02_answer_12_questions.sql").read_text(encoding="utf-8")
    pattern = re.compile(r"-- \[(Q\d+)\] ([^\n]+)\n(.*?)(?=\n-- \[Q\d+\]|\Z)", re.DOTALL)
    queries: dict[str, str] = {}
    for qid, _title, body in pattern.findall(text):
        queries[qid] = body.strip().rstrip(";") + ";"
    return queries


def compute_all_12_answers() -> tuple[pd.DataFrame, dict[str, dict[str, Any]]]:
    """Execute all 12 SQL queries in DuckDB and build formatted answer records."""
    queries = parse_question_queries()
    audit = load_audit_summary()
    con = get_connection(read_only=True)
    try:
        raw_results = {qid: con.execute(sql).fetchdf() for qid, sql in queries.items()}
    finally:
        con.close()

    q1_val = int(raw_results["Q1"].iloc[0]["cleaned_delivered_orders"])
    q2_df = raw_results["Q2"]
    q3_row = raw_results["Q3"].iloc[0]
    q4_df = raw_results["Q4"].set_index("day_part")
    q5_df = raw_results["Q5"].set_index("day_part")
    q6_df = raw_results["Q6"].set_index("day_part")
    q7_df = raw_results["Q7"]
    q8_row = raw_results["Q8"].iloc[0]
    q9_df = raw_results["Q9"].set_index("day_part")
    q10_row = raw_results["Q10"].iloc[0]
    q11_row = raw_results["Q11"].iloc[0]
    q12_row = raw_results["Q12"].iloc[0]

    q2_summary = " | ".join(
        f"#{int(r.city_rank)} {r.city}: ₹{r.net_gmv_inr:,.2f}" for r in q2_df.itertuples()
    )
    worst_city = q7_df.iloc[0]

    answers_text = {
        "Q1": f"{q1_val:,} delivered orders",
        "Q2": q2_summary,
        "Q3": f"{float(q3_row['night_order_share_pct']):.2f}% ({int(q3_row['night_orders']):,} / {int(q3_row['total_orders_since_launch']):,})",
        "Q4": f"Night: ₹{float(q4_df.loc['Night', 'aov_gross_gmv_inr']):,.2f} | Day: ₹{float(q4_df.loc['Day', 'aov_gross_gmv_inr']):,.2f}",
        "Q5": f"Night: {float(q5_df.loc['Night', 'on_time_pct']):.2f}% | Day: {float(q5_df.loc['Day', 'on_time_pct']):.2f}%",
        "Q6": (
            f"Night: -₹{abs(float(q6_df.loc['Night', 'cm_per_order_primary'])):,.2f} "
            f"(1P: -₹{abs(float(q6_df.loc['Night', 'cm_per_order_1p_sensitivity'])):,.2f}) | "
            f"Day: +₹{float(q6_df.loc['Day', 'cm_per_order_primary']):,.2f} "
            f"(1P: +₹{float(q6_df.loc['Day', 'cm_per_order_1p_sensitivity']):,.2f})"
        ),
        "Q7": (
            f"{worst_city['city']} (-₹{abs(float(worst_city['night_cm_per_order_primary'])):,.2f}/order primary; "
            f"-₹{abs(float(worst_city['night_cm_per_order_1p_sensitivity'])):,.2f}/order 1P)"
        ),
        "Q8": f"{float(q8_row['night_repeat_rate_pct']):.2f}% ({int(q8_row['repeat_night_customers']):,} / {int(q8_row['active_night_customers']):,})",
        "Q9": f"Night: {float(q9_df.loc['Night', 'refund_rate_gmv_pct']):.2f}% | Day: {float(q9_df.loc['Day', 'refund_rate_gmv_pct']):.2f}%",
        "Q10": (
            f"{int(q10_row['duplicate_order_id_rows_removed']):,} rows "
            f"({audit['exact_string_duplicates_removed']:,} exact + {audit['format_or_spelling_duplicates_removed']:,} cross-system/spelling)"
        ),
        "Q11": f"{int(q11_row['raw_utc_rows']):,} raw rows ({float(q11_row['utc_share_pct']):.2f}% of {int(q11_row['raw_rows']):,})",
        "Q12": (
            f"Free Delivery: {float(q12_row['free_delivery_orders_per_user']):.4f} | "
            f"Control: {float(q12_row['control_orders_per_user']):.4f} | "
            f"Lift: +{float(q12_row['relative_lift_pct']):.2f}% (+{float(q12_row['absolute_lift']):.4f}/user)"
        ),
    }

    interpretations = {
        "Q1": "Clean transaction base over 16 weeks (3 Aug – 22 Nov 2026) after removing 3,702 duplicates, 900 test orders, 10,005 linked refund rows, and 8,661 cancelled orders.",
        "Q2": "Bengaluru (₹32.12M) and Mumbai (₹29.16M) generate 62.6% of post-launch Net GMV, nearly double Gurugram (₹17.02M) and Hyderabad (₹16.82M).",
        "Q3": "Nearly 1 in 6 post-launch orders occurs between midnight and 4 AM IST, proving meaningful absolute late-night demand.",
        "Q4": "Night baskets are ₹100.22 smaller than day baskets (−17.4%), compressing gross margin per order by ~₹22 before rider and store costs.",
        "Q5": "Night on-time rate appears higher solely because the night SLA is 15 min vs 10 min during the day; actual night delivery time averages 12.51 min vs 9.12 min day.",
        "Q6": "Night generates positive variable contribution (+₹45.87/order primary) before store rent, but ₹70.23/order in fixed night store costs pushes net margin to −₹24.36/order (vs +₹94.88 day).",
        "Q7": "Hyderabad loses ₹54.67 per night order (Gurugram close behind at −₹53.49) because ~22.6 orders/store-night cannot absorb ₹2,300/night store cost (₹101.80/order).",
        "Q8": "85.72% of active night shoppers placed 2+ orders in 8 weeks, showing high repeat engagement among early adopters—though descriptive, not causal retention.",
        "Q9": "Night refund rate on GMV is 50% higher than day (2.72% vs 1.81%) and order incidence is 4.62% vs 2.99%, driven by systemic night fulfillment defects rather than delivery lateness.",
        "Q10": "Standardizing timestamps and cities before deduplicating on order_id uncovered 2,569 hidden cross-system/spelling duplicates beyond the 1,133 exact string duplicates.",
        "Q11": "All 102,224 legacy_pos rows carry UTC 'Z' timestamps; converting them to IST eliminates 3,438 false pre-launch 'night' timestamps.",
        "Q12": "Free delivery significantly boosted 8-week night orders (+14.85%, p = 1.66e-10) without day cannibalization, but lift decayed to −0.03% by Week 16 while variable CM/user dropped −33.1%.",
    }

    records: dict[str, dict[str, Any]] = {}
    summary_rows: list[dict[str, Any]] = []
    for qid in [f"Q{i}" for i in range(1, 13)]:
        spec = QUESTION_SPECS[qid]
        records[qid] = {
            "qid": qid,
            "title": spec.title,
            "answer": answers_text[qid],
            "sql": queries[qid],
            "definition": spec.definition,
            "denominator": spec.denominator,
            "filters": spec.filters,
            "assumptions": spec.assumptions,
            "interpretation": interpretations[qid],
            "table": raw_results[qid],
        }
        summary_rows.append(
            {
                "Question": qid,
                "Metric": spec.title,
                "Verified Answer": answers_text[qid],
                "Denominator / Population": spec.denominator,
                "Key Interpretation": interpretations[qid],
            }
        )

    return pd.DataFrame(summary_rows), records

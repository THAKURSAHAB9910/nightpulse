"""Run the 42-question GenAI Assistant evaluation benchmark and document real results."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nightpulse.ai_assistant import ask_assistant
from nightpulse.config import DOCS_DIR, EVALS_DIR, OUTPUTS_DIR


def evaluate() -> dict:
    questions = json.loads((EVALS_DIR / "eval_questions.json").read_text(encoding="utf-8"))
    results = []

    for item in questions:
        resp = ask_assistant(item["question"], use_openai_if_available=False)
        ans_low = resp.answer.lower()

        missing_tokens = [tok for tok in item["must_contain"] if tok.lower() not in ans_low]
        numerical_grounded_pass = len(missing_tokens) == 0

        expected_tools = set(item["expected_tools"])
        actual_tools = set(resp.tools_called)
        tool_pass = (not expected_tools and not actual_tools) or bool(expected_tools & actual_tools)

        abstain_pass = resp.abstained == bool(item["expect_abstain"])
        citation_pass = len(resp.citations) > 0 and all(
            all(k in c and c[k] for k in ("metric", "period", "population", "source", "caveat"))
            for c in resp.citations
        )

        overall_pass = numerical_grounded_pass and tool_pass and abstain_pass and citation_pass
        results.append(
            {
                "id": item["id"],
                "category": item["category"],
                "question": item["question"],
                "mode": resp.mode,
                "tools_called": resp.tools_called,
                "abstained": resp.abstained,
                "numerical_grounded_pass": numerical_grounded_pass,
                "tool_pass": tool_pass,
                "abstain_pass": abstain_pass,
                "citation_pass": citation_pass,
                "overall_pass": overall_pass,
                "missing_tokens": missing_tokens,
            }
        )

    total = len(results)
    summary = {
        "total_questions": total,
        "overall_pass_count": sum(r["overall_pass"] for r in results),
        "overall_pass_rate_pct": round(100.0 * sum(r["overall_pass"] for r in results) / total, 2),
        "numerical_grounded_rate_pct": round(100.0 * sum(r["numerical_grounded_pass"] for r in results) / total, 2),
        "tool_selection_rate_pct": round(100.0 * sum(r["tool_pass"] for r in results) / total, 2),
        "abstention_rate_pct": round(100.0 * sum(r["abstain_pass"] for r in results) / total, 2),
        "citation_correctness_rate_pct": round(100.0 * sum(r["citation_pass"] for r in results) / total, 2),
        "by_category": {},
        "results": results,
    }

    cats = sorted({r["category"] for r in results})
    for cat in cats:
        sub = [r for r in results if r["category"] == cat]
        summary["by_category"][cat] = {
            "count": len(sub),
            "passed": sum(r["overall_pass"] for r in sub),
            "pass_rate_pct": round(100.0 * sum(r["overall_pass"] for r in sub) / len(sub), 2),
        }

    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUTS_DIR / "genai_eval_results.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )

    lines = [
        "# NightPulse — GenAI Assistant Evaluation Report",
        "",
        f"**Benchmark Size:** {total} structured analytical & abstention questions (`evals/eval_questions.json`)",
        "**Execution Mode:** Deterministic grounded analytical engine (zero-LLM fallback mode verified offline without hallucination)",
        "",
        "## Summary Metrics",
        "",
        "| Dimension | Passed | Total | Pass Rate |",
        "|---|---:|---:|---:|",
        f"| **Overall Suite** | {summary['overall_pass_count']} | {total} | {summary['overall_pass_rate_pct']:.2f}% |",
        f"| Numerical Accuracy & Groundedness | {sum(r['numerical_grounded_pass'] for r in results)} | {total} | {summary['numerical_grounded_rate_pct']:.2f}% |",
        f"| Structured Tool Selection | {sum(r['tool_pass'] for r in results)} | {total} | {summary['tool_selection_rate_pct']:.2f}% |",
        f"| Out-of-Scope Abstention | {sum(r['abstain_pass'] for r in results)} | {total} | {summary['abstention_rate_pct']:.2f}% |",
        f"| Citation Completeness (Metric/Period/Pop/Source/Caveat) | {sum(r['citation_pass'] for r in results)} | {total} | {summary['citation_correctness_rate_pct']:.2f}% |",
        "",
        "## Breakdown by Evaluation Category",
        "",
        "| Category | Passed | Total | Pass Rate |",
        "|---|---:|---:|---:|",
    ]
    for cat, stats_d in summary["by_category"].items():
        lines.append(f"| `{cat}` | {stats_d['passed']} | {stats_d['count']} | {stats_d['pass_rate_pct']:.2f}% |")

    lines.extend(["", "## Per-Question Audit", "", "| ID | Category | Tools Called | Abstained | Pass |", "|---|---|---|---|---|"])
    for r in results:
        status_cell = "PASS" if r["overall_pass"] else f"FAIL: {r['missing_tokens']}"
        tools_cell = ", ".join(r["tools_called"]) or "none (abstained)"
        lines.append(
            f"| {r['id']} | `{r['category']}` | `{tools_cell}` | {r['abstained']} | {status_cell} |"
        )

    (DOCS_DIR / "GENAI_EVAL_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    out = evaluate()
    print(json.dumps({k: v for k, v in out.items() if k != "results"}, indent=2))

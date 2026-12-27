# NightPulse — GenAI Assistant Evaluation Report

**Benchmark Size:** 42 structured analytical & abstention questions (`evals/eval_questions.json`)
**Execution Mode:** Deterministic grounded analytical engine (zero-LLM fallback mode verified offline without hallucination)

## Summary Metrics

| Dimension | Passed | Total | Pass Rate |
|---|---:|---:|---:|
| **Overall Suite** | 42 | 42 | 100.00% |
| Numerical Accuracy & Groundedness | 42 | 42 | 100.00% |
| Structured Tool Selection | 42 | 42 | 100.00% |
| Out-of-Scope Abstention | 42 | 42 | 100.00% |
| Citation Completeness (Metric/Period/Pop/Source/Caveat) | 42 | 42 | 100.00% |

## Breakdown by Evaluation Category

| Category | Passed | Total | Pass Rate |
|---|---:|---:|---:|
| `abstention` | 8 | 8 | 100.00% |
| `citation_correctness` | 3 | 3 | 100.00% |
| `consistency` | 6 | 6 | 100.00% |
| `groundedness` | 2 | 2 | 100.00% |
| `numerical_accuracy` | 12 | 12 | 100.00% |
| `tool_selection` | 11 | 11 | 100.00% |

## Per-Question Audit

| ID | Category | Tools Called | Abstained | Pass |
|---|---|---|---|---|
| E01 | `numerical_accuracy` | `get_metric` | False | PASS |
| E02 | `numerical_accuracy` | `get_metric` | False | PASS |
| E03 | `numerical_accuracy` | `get_metric` | False | PASS |
| E04 | `numerical_accuracy` | `get_metric` | False | PASS |
| E05 | `numerical_accuracy` | `get_metric` | False | PASS |
| E06 | `numerical_accuracy` | `get_metric` | False | PASS |
| E07 | `numerical_accuracy` | `get_metric` | False | PASS |
| E08 | `numerical_accuracy` | `get_metric` | False | PASS |
| E09 | `numerical_accuracy` | `get_metric` | False | PASS |
| E10 | `numerical_accuracy` | `get_metric` | False | PASS |
| E11 | `numerical_accuracy` | `get_metric` | False | PASS |
| E12 | `numerical_accuracy` | `get_metric` | False | PASS |
| E13 | `tool_selection` | `compare_city_performance` | False | PASS |
| E14 | `tool_selection` | `compare_city_performance` | False | PASS |
| E15 | `tool_selection` | `get_cost_decomposition, get_cost_decomposition` | False | PASS |
| E16 | `tool_selection` | `get_cost_decomposition, get_cost_decomposition` | False | PASS |
| E17 | `tool_selection` | `get_experiment_result` | False | PASS |
| E18 | `tool_selection` | `get_experiment_result` | False | PASS |
| E19 | `tool_selection` | `get_experiment_result` | False | PASS |
| E20 | `tool_selection` | `get_customer_analysis` | False | PASS |
| E21 | `tool_selection` | `run_scenario` | False | PASS |
| E22 | `tool_selection` | `get_metric_definition, get_metric` | False | PASS |
| E23 | `tool_selection` | `generate_management_summary` | False | PASS |
| E24 | `citation_correctness` | `get_cost_decomposition, get_cost_decomposition` | False | PASS |
| E25 | `citation_correctness` | `compare_city_performance` | False | PASS |
| E26 | `citation_correctness` | `get_experiment_result, get_customer_analysis` | False | PASS |
| E27 | `abstention` | `none (abstained)` | True | PASS |
| E28 | `abstention` | `none (abstained)` | True | PASS |
| E29 | `abstention` | `none (abstained)` | True | PASS |
| E30 | `abstention` | `none (abstained)` | True | PASS |
| E31 | `abstention` | `none (abstained)` | True | PASS |
| E32 | `abstention` | `none (abstained)` | True | PASS |
| E33 | `abstention` | `none (abstained)` | True | PASS |
| E34 | `abstention` | `none (abstained)` | True | PASS |
| E35 | `consistency` | `get_metric` | False | PASS |
| E36 | `consistency` | `get_metric` | False | PASS |
| E37 | `consistency` | `compare_city_performance` | False | PASS |
| E38 | `consistency` | `compare_city_performance` | False | PASS |
| E39 | `consistency` | `get_experiment_result` | False | PASS |
| E40 | `consistency` | `get_experiment_result` | False | PASS |
| E41 | `groundedness` | `run_scenario` | False | PASS |
| E42 | `groundedness` | `get_metric_definition` | False | PASS |

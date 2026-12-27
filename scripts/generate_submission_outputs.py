"""Generate structured CSV/JSON deliverables for all 12 answers, city matrix, and scenarios."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nightpulse.cities import compute_city_opportunity_matrix
from nightpulse.config import OUTPUTS_DIR
from nightpulse.experiment import get_experiment_overview, get_weekly_experiment_trajectory
from nightpulse.financials import get_sensitivity_comparison
from nightpulse.questions import compute_all_12_answers
from nightpulse.simulator import get_standard_scenarios


def main() -> None:
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    summary_df, _ = compute_all_12_answers()
    summary_df.to_csv(OUTPUTS_DIR / "answers_12_questions.csv", index=False)

    get_sensitivity_comparison().to_csv(OUTPUTS_DIR / "financial_sensitivities.csv", index=False)
    compute_city_opportunity_matrix().to_csv(OUTPUTS_DIR / "city_opportunity_matrix.csv", index=False)
    get_standard_scenarios().to_csv(OUTPUTS_DIR / "nightshift_scenarios.csv", index=False)
    get_weekly_experiment_trajectory().to_csv(OUTPUTS_DIR / "experiment_weekly_trajectory.csv", index=False)

    exp_ov = get_experiment_overview()
    exp_ov_serializable = {
        k: v.to_dict(orient="records") if hasattr(v, "to_dict") else v
        for k, v in exp_ov.items()
    }
    (OUTPUTS_DIR / "experiment_summary.json").write_text(
        json.dumps(exp_ov_serializable, indent=2, default=str),
        encoding="utf-8",
    )
    print("Generated all output artifacts in", OUTPUTS_DIR)


if __name__ == "__main__":
    main()

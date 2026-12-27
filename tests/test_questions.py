"""Regression tests verifying all 12 challenge answers and SQL reproducibility."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nightpulse.questions import compute_all_12_answers


def test_all_12_questions_verified_values() -> None:
    summary_df, records = compute_all_12_answers()
    assert len(summary_df) == 12
    assert set(records.keys()) == {f"Q{i}" for i in range(1, 13)}

    assert records["Q1"]["table"].iloc[0]["cleaned_delivered_orders"] == 316_981

    q2 = records["Q2"]["table"].set_index("city")
    assert list(q2.index) == ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"]
    assert float(q2.loc["Bengaluru", "net_gmv_inr"]) == 32_123_771.74

    assert float(records["Q3"]["table"].iloc[0]["night_order_share_pct"]) == 16.8904

    q4 = records["Q4"]["table"].set_index("day_part")
    assert float(q4.loc["Night", "aov_gross_gmv_inr"]) == 475.08
    assert float(q4.loc["Day", "aov_gross_gmv_inr"]) == 575.30

    q5 = records["Q5"]["table"].set_index("day_part")
    assert round(float(q5.loc["Night", "on_time_pct"]), 2) == 80.31
    assert round(float(q5.loc["Day", "on_time_pct"]), 2) == 66.58

    q6 = records["Q6"]["table"].set_index("day_part")
    assert float(q6.loc["Night", "cm_per_order_primary"]) == -24.36
    assert float(q6.loc["Night", "cm_per_order_1p_sensitivity"]) == -34.44
    assert float(q6.loc["Day", "cm_per_order_primary"]) == 94.88

    assert records["Q7"]["table"].iloc[0]["city"] == "Hyderabad"
    assert float(records["Q7"]["table"].iloc[0]["night_cm_per_order_primary"]) == -54.67

    assert round(float(records["Q8"]["table"].iloc[0]["night_repeat_rate_pct"]), 2) == 85.72

    q9 = records["Q9"]["table"].set_index("day_part")
    assert round(float(q9.loc["Night", "refund_rate_gmv_pct"]), 2) == 2.72
    assert round(float(q9.loc["Day", "refund_rate_gmv_pct"]), 2) == 1.81

    assert int(records["Q10"]["table"].iloc[0]["duplicate_order_id_rows_removed"]) == 3_702
    assert int(records["Q11"]["table"].iloc[0]["raw_utc_rows"]) == 102_224

    q12 = records["Q12"]["table"].iloc[0]
    assert float(q12["free_delivery_orders_per_user"]) == 0.746706
    assert float(q12["control_orders_per_user"]) == 0.650129
    assert round(float(q12["relative_lift_pct"]), 2) == 14.85

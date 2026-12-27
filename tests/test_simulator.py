"""Tests for NightShift scenario simulator and City Opportunity Matrix."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nightpulse.cities import compute_city_opportunity_matrix
from nightpulse.simulator import ScenarioConfig, get_standard_scenarios, run_scenario


def test_simulator_matches_observed_baseline_at_identity() -> None:
    res = run_scenario(ScenarioConfig(name="Identity"))
    assert res["is_forecast"] is False
    assert res["delta_total_cm"] == pytest.approx(0.0, abs=1e-4)
    assert res["scenario_result"]["cm_per_order"] == pytest.approx(-24.3633, abs=0.01)


def test_simulator_monotonicity_and_presets() -> None:
    base = run_scenario(ScenarioConfig(delivery_fee_inr=0.0))
    with_fee = run_scenario(ScenarioConfig(delivery_fee_inr=25.0))
    assert (with_fee["scenario_result"]["cm_per_order"] - base["scenario_result"]["cm_per_order"]) == pytest.approx(25.0, abs=1e-4)

    presets = get_standard_scenarios()
    assert len(presets) == 3
    assert presets.iloc[1]["Net CM / Order (₹)"] > 0  # Upside flips profitable
    assert presets.iloc[2]["Net CM / Order (₹)"] < presets.iloc[0]["Net CM / Order (₹)"]


def test_city_opportunity_matrix_ranking_stability() -> None:
    default_df = compute_city_opportunity_matrix()
    margin_heavy = compute_city_opportunity_matrix({"unit_economics": 0.7, "demand_density": 0.1, "scale_gmv": 0.1, "operational_quality": 0.1})
    assert default_df.iloc[0]["city"] == "Bengaluru"
    assert margin_heavy.iloc[0]["city"] == "Bengaluru"
    assert set(default_df["city"]) == {"Bengaluru", "Mumbai", "Gurugram", "Hyderabad"}

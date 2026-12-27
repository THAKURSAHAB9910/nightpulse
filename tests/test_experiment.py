"""Tests for RCT denominators, confidence intervals, balance, and multiplicity adjustments."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from nightpulse.experiment import (
    _adjust_pvalues,
    _welch_comparison,
    get_balance_diagnostics,
    get_experiment_overview,
    get_subgroup_heterogeneity,
    get_weekly_experiment_trajectory,
)


def test_experiment_denominators_preserve_zero_order_users() -> None:
    ov = get_experiment_overview()
    assert ov["randomization_unit"] == "customer_id"
    assert ov["total_assigned_users"] == 42_000
    assert ov["unique_assigned_users"] == 42_000
    assert ov["assignment_duplicates"] == 0
    assert ov["primary_itt"]["n_treatment"] == 21_098
    assert ov["primary_itt"]["n_control"] == 20_902
    assert ov["zero_night_order_users_treatment"] > 15_000
    assert ov["zero_night_order_users_control"] > 15_000
    assert ov["primary_itt"]["p_value"] < 1e-8


def test_welch_ci_and_multiplicity_adjustments() -> None:
    trt = np.array([1.0, 2.0, 0.0, 1.0, 3.0, 0.0, 2.0, 1.0])
    ctrl = np.array([0.0, 1.0, 0.0, 0.0, 1.0, 1.0, 0.0, 1.0])
    res = _welch_comparison(trt, ctrl)
    assert res["ci_abs_low"] < res["absolute_lift"] < res["ci_abs_high"]
    assert res["ci_rel_low_pct"] < res["relative_lift_pct"] < res["ci_rel_high_pct"]

    holm, bh = _adjust_pvalues([0.001, 0.02, 0.04, 0.50])
    assert holm[0] <= holm[1] <= holm[2] <= holm[3] <= 1.0
    assert bh[0] <= bh[1] <= bh[2] <= bh[3] <= 1.0
    assert all(h >= b - 1e-12 for h, b in zip(holm, bh))


def test_balance_and_weekly_novelty_decay() -> None:
    bal = get_balance_diagnostics()
    assert bal["city_chi2_p_value"] > 0.10
    assert (bal["covariate_balance"]["SMD"].abs() < 0.05).all()

    wk = get_weekly_experiment_trajectory()
    assert len(wk) == 8
    assert wk.iloc[0]["relative_lift_pct"] > 30.0
    assert abs(wk.iloc[-1]["relative_lift_pct"]) < 1.0
    assert wk.iloc[-1]["p_value"] > 0.50

    sub = get_subgroup_heterogeneity()
    assert len(sub["by_city"]) == 4
    assert len(sub["by_pre_launch_tier"]) == 4

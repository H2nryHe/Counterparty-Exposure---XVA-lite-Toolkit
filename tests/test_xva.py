from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from xva_lite_toolkit.xva import (
    FlatCreditCurveConfig,
    build_cva_comparison_table,
    build_cva_interpretation_markdown,
    build_cva_profile_table,
    compute_cva_comparison,
    compute_discount_factors,
    compute_incremental_default_probabilities,
    compute_unilateral_cva,
)


def test_incremental_default_probabilities_are_non_negative_and_bounded() -> None:
    time_grid = np.array([0.0, 0.5, 1.0, 2.0])

    increments = compute_incremental_default_probabilities(time_grid, hazard_rate=0.03)

    assert np.all(increments >= 0.0)
    assert np.sum(increments) < 1.0
    assert increments[0] == pytest.approx(0.0)


def test_discount_factors_decline_with_positive_discount_rate() -> None:
    time_grid = np.array([0.0, 0.5, 1.0])

    factors = compute_discount_factors(time_grid, discount_rate=0.02)

    assert np.allclose(factors[0], 1.0)
    assert np.all(np.diff(factors) <= 0.0)


def test_unilateral_cva_is_zero_for_zero_exposure() -> None:
    result = compute_unilateral_cva(
        ee=np.zeros(4),
        time_grid=np.array([0.0, 0.5, 1.0, 1.5]),
        credit_config=FlatCreditCurveConfig(
            hazard_rate=0.02, recovery_rate=0.4, discount_rate=0.01
        ),
        scenario="zero",
    )

    assert result.cva == pytest.approx(0.0)
    assert np.allclose(result.contributions, 0.0)


def test_unilateral_cva_is_zero_when_loss_given_default_is_zero() -> None:
    result = compute_unilateral_cva(
        ee=np.array([0.0, 1.0, 1.5]),
        time_grid=np.array([0.0, 0.5, 1.0]),
        credit_config=FlatCreditCurveConfig(
            hazard_rate=0.02, recovery_rate=1.0, discount_rate=0.01
        ),
        scenario="zero_lgd",
    )

    assert result.cva == pytest.approx(0.0)


def test_cva_comparison_preserves_order_when_exposure_mitigation_reduces_ee() -> None:
    comparison = compute_cva_comparison(
        ee_by_scenario={
            "unnetted": np.array([0.0, 10.0, 10.0]),
            "netted": np.array([0.0, 6.0, 6.0]),
            "collateralized": np.array([0.0, 2.0, 2.0]),
        },
        time_grid=np.array([0.0, 0.5, 1.0]),
        credit_config=FlatCreditCurveConfig(
            hazard_rate=0.03, recovery_rate=0.4, discount_rate=0.01
        ),
    )

    assert (
        comparison.scenario_results["unnetted"].cva
        >= comparison.scenario_results["netted"].cva
    )
    assert (
        comparison.scenario_results["netted"].cva
        >= comparison.scenario_results["collateralized"].cva
    )


def test_reporting_helpers_create_expected_outputs() -> None:
    comparison = compute_cva_comparison(
        ee_by_scenario={
            "unnetted": np.array([0.0, 10.0, 10.0]),
            "netted": np.array([0.0, 6.0, 6.0]),
            "collateralized": np.array([0.0, 2.0, 2.0]),
        },
        time_grid=np.array([0.0, 0.5, 1.0]),
        credit_config=FlatCreditCurveConfig(
            hazard_rate=0.03, recovery_rate=0.4, discount_rate=0.01
        ),
    )

    comparison_table = build_cva_comparison_table(comparison)
    profile_table = build_cva_profile_table(comparison)
    interpretation = build_cva_interpretation_markdown(comparison)

    assert isinstance(comparison_table, pd.DataFrame)
    assert isinstance(profile_table, pd.DataFrame)
    assert list(comparison_table["scenario"]) == ["unnetted", "netted", "collateralized"]
    assert "Formula used:" in interpretation
    assert "wrong-way risk" in interpretation

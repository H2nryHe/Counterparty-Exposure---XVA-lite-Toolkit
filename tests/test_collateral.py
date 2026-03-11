from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from xva_lite_toolkit.collateral import (
    CollateralAgreementConfig,
    apply_variation_margin,
    build_collateral_profile_table,
    build_collateral_summary_table,
    compute_collateralized_exposure_analytics,
    save_collateral_impact_plot,
)


def test_zero_threshold_and_zero_mta_fully_collateralize_positive_mtm_on_call_dates() -> None:
    mtm = np.array([[0.0, 2.0, 3.0], [1.0, -1.0, 4.0]])
    config = CollateralAgreementConfig(
        threshold=0.0,
        minimum_transfer_amount=0.0,
        call_interval_steps=1,
    )

    collateral_balance, collateralized_mtm = apply_variation_margin(mtm, config)

    assert np.array_equal(collateral_balance, np.maximum(mtm, 0.0))
    assert np.all(collateralized_mtm <= 0.0)


def test_large_threshold_leaves_exposure_unchanged() -> None:
    mtm = np.array([[0.0, 2.0, 3.0], [1.0, -1.0, 4.0]])
    config = CollateralAgreementConfig(
        threshold=100.0,
        minimum_transfer_amount=0.0,
        call_interval_steps=1,
    )

    collateral_balance, collateralized_mtm = apply_variation_margin(mtm, config)

    assert np.array_equal(collateral_balance, np.zeros_like(mtm))
    assert np.array_equal(collateralized_mtm, mtm)


def test_mta_prevents_small_collateral_moves() -> None:
    mtm = np.array([[0.0, 1.2, 1.4]])
    config = CollateralAgreementConfig(
        threshold=1.0,
        minimum_transfer_amount=0.5,
        call_interval_steps=1,
    )

    collateral_balance, _ = apply_variation_margin(mtm, config)

    assert np.array_equal(collateral_balance, np.array([[0.0, 0.0, 0.0]]))


def test_collateralized_exposure_is_not_above_uncollateralized_exposure() -> None:
    mtm = np.array([[0.0, 4.0, 1.0], [2.0, 3.0, -1.0], [-1.0, 5.0, 2.0]])
    comparison = compute_collateralized_exposure_analytics(
        netting_set_mtm=mtm,
        time_grid=np.array([0.0, 0.5, 1.0]),
        config=CollateralAgreementConfig(
            threshold=1.0,
            minimum_transfer_amount=0.0,
            call_interval_steps=1,
        ),
        confidence_levels=(0.95,),
    )

    assert np.all(
        comparison.collateralized_analytics.exposure
        <= comparison.uncollateralized_analytics.exposure
    )
    assert np.all(
        comparison.collateralized_analytics.ee <= comparison.uncollateralized_analytics.ee
    )


def test_call_interval_keeps_previous_collateral_between_margin_dates() -> None:
    mtm = np.array([[0.0, 4.0, 1.0, 3.0]])
    config = CollateralAgreementConfig(
        threshold=0.0,
        minimum_transfer_amount=0.0,
        call_interval_steps=2,
    )

    collateral_balance, _ = apply_variation_margin(mtm, config)

    assert np.array_equal(collateral_balance, np.array([[0.0, 0.0, 1.0, 1.0]]))


def test_reporting_helpers_and_plot_generation(tmp_path) -> None:
    mtm = np.array([[0.0, 4.0, 1.0], [2.0, 3.0, -1.0], [-1.0, 5.0, 2.0]])
    comparison = compute_collateralized_exposure_analytics(
        netting_set_mtm=mtm,
        time_grid=np.array([0.0, 0.5, 1.0]),
        config=CollateralAgreementConfig(
            threshold=1.0,
            minimum_transfer_amount=0.5,
            call_interval_steps=1,
        ),
        confidence_levels=(0.95,),
    )

    profile = build_collateral_profile_table(comparison)
    summary = build_collateral_summary_table(comparison)
    figure_path = save_collateral_impact_plot(
        comparison, tmp_path / "collateral.png", pfe_level=0.95
    )

    assert list(profile.columns) == [
        "time_years",
        "avg_collateral_balance",
        "uncollateralized_ee",
        "collateralized_ee",
        "ee_reduction",
        "uncollateralized_pfe_95",
        "collateralized_pfe_95",
        "pfe_95_reduction",
    ]
    assert isinstance(summary, pd.DataFrame)
    assert summary.loc[0, "threshold"] == pytest.approx(1.0)
    assert figure_path.exists()

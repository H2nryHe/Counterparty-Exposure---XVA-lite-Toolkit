from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from xva_lite_toolkit.exposure import (
    build_exposure_profile_table,
    build_exposure_summary_table,
    compute_ee,
    compute_epe,
    compute_exposure_analytics,
    compute_pfe,
    positive_exposure,
    save_exposure_profile_plot,
)


def test_positive_exposure_clips_negative_mtm_values() -> None:
    mtm = np.array([[-2.0, 1.5], [3.0, -4.0]])

    result = positive_exposure(mtm)

    assert np.array_equal(result, np.array([[0.0, 1.5], [3.0, 0.0]]))


def test_exposure_analytics_matches_manual_expectations() -> None:
    mtm = np.array(
        [
            [-1.0, 2.0, 0.0],
            [1.0, 4.0, -3.0],
            [3.0, -1.0, 2.0],
        ]
    )
    time_grid = np.array([0.0, 0.5, 1.0])

    analytics = compute_exposure_analytics(mtm, time_grid, confidence_levels=(0.95,))

    expected_exposure = np.array(
        [
            [0.0, 2.0, 0.0],
            [1.0, 4.0, 0.0],
            [3.0, 0.0, 2.0],
        ]
    )
    assert np.allclose(analytics.exposure, expected_exposure)
    assert np.allclose(analytics.ee, np.array([4.0 / 3.0, 2.0, 2.0 / 3.0]))
    assert analytics.epe == pytest.approx(1.5)
    assert np.allclose(analytics.pfe[0.95], np.quantile(expected_exposure, 0.95, axis=0))


def test_compute_epe_uses_arithmetic_mean_without_time_grid() -> None:
    ee = np.array([0.0, 1.0, 2.0, 3.0])

    assert compute_epe(ee) == pytest.approx(1.5)


def test_compute_epe_uses_time_weighted_average_with_time_grid() -> None:
    ee = np.array([0.0, 2.0, 4.0])
    time_grid = np.array([0.0, 1.0, 3.0])

    assert compute_epe(ee, time_grid) == pytest.approx(2.3333333333333335)


def test_invalid_confidence_level_raises() -> None:
    exposure = np.array([[0.0, 1.0], [2.0, 3.0]])

    with pytest.raises(ValueError, match="strictly between 0 and 1"):
        compute_pfe(exposure, confidence_levels=(1.0,))


def test_reporting_helpers_create_expected_outputs(tmp_path) -> None:
    mtm = np.array(
        [
            [0.0, 2.0, -1.0],
            [1.0, 0.5, 3.0],
            [2.0, -0.5, 1.0],
        ]
    )
    analytics = compute_exposure_analytics(
        mtm, np.array([0.0, 0.5, 1.0]), confidence_levels=(0.95, 0.99)
    )

    profile = build_exposure_profile_table(analytics)
    summary = build_exposure_summary_table(analytics)
    figure_path = save_exposure_profile_plot(analytics, tmp_path / "exposure.png")

    assert list(profile.columns) == ["time_years", "ee", "pfe_95", "pfe_99"]
    assert isinstance(summary, pd.DataFrame)
    assert summary.loc[0, "max_ee"] == pytest.approx(np.max(analytics.ee))
    assert figure_path.exists()


def test_compute_ee_matches_mean_exposure() -> None:
    exposure = np.array([[0.0, 2.0], [1.0, 4.0], [3.0, 0.0]])

    assert np.allclose(compute_ee(exposure), np.array([4.0 / 3.0, 2.0]))

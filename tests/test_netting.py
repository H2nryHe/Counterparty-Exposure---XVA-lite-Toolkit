from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from xva_lite_toolkit.netting import (
    aggregate_netting_set_mtm,
    build_netting_profile_table,
    build_netting_summary_table,
    build_trade_summary_table,
    compute_netting_set_analytics,
    save_netting_impact_plot,
)


def test_aggregate_netting_set_mtm_sums_trade_values_before_clipping() -> None:
    trade_mtm = {
        "trade_a": np.array([[1.0, -3.0], [2.0, -1.0]]),
        "trade_b": np.array([[-4.0, 5.0], [1.0, 2.0]]),
    }

    aggregated = aggregate_netting_set_mtm(trade_mtm)

    expected = np.array([[-3.0, 2.0], [3.0, 1.0]])
    assert np.array_equal(aggregated, expected)


def test_netted_exposure_is_never_above_sum_of_standalone_exposures() -> None:
    trade_mtm = {
        "trade_a": np.array([[5.0, -2.0], [4.0, 1.0], [-1.0, 3.0]]),
        "trade_b": np.array([[-4.0, 1.0], [-2.0, -3.0], [2.0, -1.0]]),
    }
    comparison = compute_netting_set_analytics(trade_mtm, time_grid=np.array([0.0, 1.0]))

    assert np.all(comparison.netted_analytics.exposure <= comparison.standalone_exposure_sum)
    assert np.all(comparison.netted_analytics.ee <= comparison.standalone_ee_sum)


def test_mismatched_trade_shapes_raise() -> None:
    trade_mtm = {
        "trade_a": np.ones((2, 3)),
        "trade_b": np.ones((2, 4)),
    }

    with pytest.raises(ValueError, match="does not match expected"):
        compute_netting_set_analytics(trade_mtm, time_grid=np.array([0.0, 0.5, 1.0]))


def test_reporting_helpers_and_plot_generation(tmp_path) -> None:
    trade_mtm = {
        "trade_a": np.array([[2.0, -1.0, 3.0], [0.5, 1.5, -2.0], [1.0, 2.0, 0.5]]),
        "trade_b": np.array([[-1.0, 2.0, -1.0], [-0.5, -2.0, 1.0], [1.5, -1.0, -0.5]]),
    }
    comparison = compute_netting_set_analytics(
        trade_mtm,
        time_grid=np.array([0.0, 0.5, 1.0]),
        confidence_levels=(0.95,),
    )

    profile = build_netting_profile_table(comparison)
    summary = build_netting_summary_table(comparison)
    trade_summary = build_trade_summary_table(comparison)
    figure_path = save_netting_impact_plot(comparison, tmp_path / "netting.png", pfe_level=0.95)

    assert list(profile.columns) == [
        "time_years",
        "standalone_ee_sum",
        "netted_ee",
        "ee_benefit",
        "standalone_pfe_95_sum",
        "netted_pfe_95",
        "pfe_95_benefit",
    ]
    assert isinstance(summary, pd.DataFrame)
    assert isinstance(trade_summary, pd.DataFrame)
    assert trade_summary.shape[0] == 2
    assert summary.loc[0, "n_trades"] == 2
    assert figure_path.exists()

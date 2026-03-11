"""Aggregation logic for netting-set exposure analysis."""

from __future__ import annotations

from collections.abc import Iterable

import numpy as np

from xva_lite_toolkit.exposure import compute_exposure_analytics
from xva_lite_toolkit.netting.models import NettingSetComparison


def _coerce_trade_mtm(
    trade_mtm: dict[str, np.ndarray | list[list[float]]],
) -> dict[str, np.ndarray]:
    if not trade_mtm:
        raise ValueError("trade_mtm must contain at least one trade")

    normalized: dict[str, np.ndarray] = {}
    expected_shape: tuple[int, int] | None = None

    for trade_id, mtm in trade_mtm.items():
        mtm_array = np.asarray(mtm, dtype=float)
        if mtm_array.ndim != 2:
            raise ValueError(f"trade {trade_id} must be a 2D array with shape (n_paths, n_times)")
        if expected_shape is None:
            expected_shape = mtm_array.shape
        elif mtm_array.shape != expected_shape:
            raise ValueError(
                f"trade {trade_id} shape {mtm_array.shape} does not match expected {expected_shape}"
            )
        normalized[trade_id] = mtm_array
    return normalized


def aggregate_netting_set_mtm(
    trade_mtm: dict[str, np.ndarray | list[list[float]]],
) -> np.ndarray:
    """Aggregate trade MtM values before positive-part clipping."""

    normalized = _coerce_trade_mtm(trade_mtm)
    return np.sum(list(normalized.values()), axis=0)


def compute_netting_set_analytics(
    trade_mtm: dict[str, np.ndarray | list[list[float]]],
    time_grid: np.ndarray | list[float],
    confidence_levels: Iterable[float] = (0.95, 0.99),
) -> NettingSetComparison:
    """Compare standalone trade exposure analytics against netted portfolio analytics."""

    normalized = _coerce_trade_mtm(trade_mtm)
    standalone = {
        trade_id: compute_exposure_analytics(mtm, time_grid, confidence_levels)
        for trade_id, mtm in normalized.items()
    }
    comparison = NettingSetComparison(
        time_grid=np.asarray(time_grid, dtype=float),
        trade_mtm=normalized,
        standalone_analytics=standalone,
        netted_analytics=compute_exposure_analytics(
            aggregate_netting_set_mtm(normalized),
            time_grid,
            confidence_levels,
        ),
    )
    comparison.validate()
    return comparison

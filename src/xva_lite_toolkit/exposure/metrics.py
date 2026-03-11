"""Core future exposure metrics derived from simulated MtM matrices."""

from __future__ import annotations

from collections.abc import Iterable

import numpy as np

from xva_lite_toolkit.exposure.models import ExposureAnalytics


def _as_2d_array(values: np.ndarray | list[list[float]]) -> np.ndarray:
    array = np.asarray(values, dtype=float)
    if array.ndim != 2:
        raise ValueError("input array must be 2D with shape (n_paths, n_times)")
    return array


def _validate_time_grid(time_grid: np.ndarray | list[float], n_times: int) -> np.ndarray:
    grid = np.asarray(time_grid, dtype=float)
    if grid.ndim != 1 or grid.shape[0] != n_times:
        raise ValueError("time_grid must be 1D with length equal to the number of time points")
    if np.any(np.diff(grid) < 0.0):
        raise ValueError("time_grid must be non-decreasing")
    return grid


def _validate_confidence_levels(confidence_levels: Iterable[float]) -> tuple[float, ...]:
    levels = tuple(float(level) for level in confidence_levels)
    if not levels:
        raise ValueError("at least one confidence level is required")
    for level in levels:
        if level <= 0.0 or level >= 1.0:
            raise ValueError("confidence levels must lie strictly between 0 and 1")
    return levels


def positive_exposure(mtm: np.ndarray | list[list[float]]) -> np.ndarray:
    """Clip future MtM values to positive exposure only."""

    mtm_array = _as_2d_array(mtm)
    return np.maximum(mtm_array, 0.0)


def compute_ee(exposure: np.ndarray | list[list[float]]) -> np.ndarray:
    """Compute expected exposure as the cross-sectional mean exposure per date."""

    exposure_array = _as_2d_array(exposure)
    return np.mean(exposure_array, axis=0)


def compute_epe(
    ee: np.ndarray | list[float], time_grid: np.ndarray | list[float] | None = None
) -> float:
    """Compute expected positive exposure from an EE profile.

    If ``time_grid`` is supplied, EPE is the time-weighted average EE over the horizon
    using trapezoidal integration. Otherwise it is the arithmetic mean across dates.
    """

    ee_array = np.asarray(ee, dtype=float)
    if ee_array.ndim != 1:
        raise ValueError("ee must be a 1D array")

    if time_grid is None:
        return float(np.mean(ee_array))

    grid = _validate_time_grid(time_grid, ee_array.shape[0])
    horizon = grid[-1] - grid[0]
    if horizon <= 0.0:
        return float(ee_array[-1])
    return float(np.trapz(ee_array, x=grid) / horizon)


def compute_pfe(
    exposure: np.ndarray | list[list[float]],
    confidence_levels: Iterable[float],
) -> dict[float, np.ndarray]:
    """Compute PFE profiles as pathwise exposure quantiles at each future date."""

    exposure_array = _as_2d_array(exposure)
    levels = _validate_confidence_levels(confidence_levels)
    return {level: np.quantile(exposure_array, level, axis=0) for level in levels}


def compute_exposure_analytics(
    mtm: np.ndarray | list[list[float]],
    time_grid: np.ndarray | list[float],
    confidence_levels: Iterable[float] = (0.95, 0.99),
) -> ExposureAnalytics:
    """Compute exposure, EE, EPE, and PFE from a future MtM matrix."""

    mtm_array = _as_2d_array(mtm)
    grid = _validate_time_grid(time_grid, mtm_array.shape[1])
    exposure = positive_exposure(mtm_array)
    ee = compute_ee(exposure)
    pfe = compute_pfe(exposure, confidence_levels)
    analytics = ExposureAnalytics(
        time_grid=grid,
        mtm=mtm_array,
        exposure=exposure,
        ee=ee,
        pfe=pfe,
        epe=compute_epe(ee, grid),
    )
    analytics.validate()
    return analytics

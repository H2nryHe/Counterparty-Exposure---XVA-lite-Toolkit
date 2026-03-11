"""Transparent unilateral CVA-style calculations."""

from __future__ import annotations

import numpy as np

from xva_lite_toolkit.xva.models import CVAComparison, CVAResult, FlatCreditCurveConfig


def _validate_time_grid(time_grid: np.ndarray | list[float]) -> np.ndarray:
    grid = np.asarray(time_grid, dtype=float)
    if grid.ndim != 1:
        raise ValueError("time_grid must be a 1D array")
    if np.any(np.diff(grid) < 0.0):
        raise ValueError("time_grid must be non-decreasing")
    return grid


def _validate_ee(ee: np.ndarray | list[float], n_times: int) -> np.ndarray:
    ee_array = np.asarray(ee, dtype=float)
    if ee_array.ndim != 1 or ee_array.shape[0] != n_times:
        raise ValueError("ee must be a 1D array with the same length as time_grid")
    return ee_array


def compute_discount_factors(
    time_grid: np.ndarray | list[float],
    discount_rate: float,
) -> np.ndarray:
    """Compute flat-rate discount factors on the supplied time grid."""

    grid = _validate_time_grid(time_grid)
    if discount_rate < 0.0:
        raise ValueError("discount_rate must be non-negative")
    return np.exp(-discount_rate * grid)


def compute_incremental_default_probabilities(
    time_grid: np.ndarray | list[float],
    hazard_rate: float,
) -> np.ndarray:
    """Compute interval default probabilities from a flat hazard rate."""

    grid = _validate_time_grid(time_grid)
    if hazard_rate < 0.0:
        raise ValueError("hazard_rate must be non-negative")

    survival = np.exp(-hazard_rate * grid)
    increments = np.zeros_like(grid)
    increments[1:] = survival[:-1] - survival[1:]
    return increments


def compute_unilateral_cva(
    ee: np.ndarray | list[float],
    time_grid: np.ndarray | list[float],
    credit_config: FlatCreditCurveConfig,
    scenario: str = "scenario",
) -> CVAResult:
    """Compute unilateral CVA from an EE profile.

    Formula:
    ``CVA ~= LGD * sum_i DF(t_i) * EE(t_i) * (Q(t_{i-1}) - Q(t_i)))``
    where ``Q`` is the survival probability implied by a flat hazard rate.
    """

    credit_config.validate()
    grid = _validate_time_grid(time_grid)
    ee_array = _validate_ee(ee, grid.shape[0])
    discount_factors = compute_discount_factors(grid, credit_config.discount_rate)
    default_increments = compute_incremental_default_probabilities(
        grid,
        credit_config.hazard_rate,
    )
    discounted_ee = discount_factors * ee_array
    contributions = credit_config.loss_given_default * discounted_ee * default_increments

    result = CVAResult(
        scenario=scenario,
        time_grid=grid,
        ee=ee_array,
        discount_factors=discount_factors,
        incremental_default_probabilities=default_increments,
        discounted_ee=discounted_ee,
        contributions=contributions,
        cva=float(np.sum(contributions)),
    )
    result.validate()
    return result


def compute_cva_comparison(
    ee_by_scenario: dict[str, np.ndarray | list[float]],
    time_grid: np.ndarray | list[float],
    credit_config: FlatCreditCurveConfig,
) -> CVAComparison:
    """Compute unilateral CVA across multiple exposure scenarios."""

    grid = _validate_time_grid(time_grid)
    results = {
        scenario: compute_unilateral_cva(ee, grid, credit_config, scenario=scenario)
        for scenario, ee in ee_by_scenario.items()
    }
    comparison = CVAComparison(
        credit_config=credit_config,
        scenario_results=results,
    )
    comparison.validate()
    return comparison

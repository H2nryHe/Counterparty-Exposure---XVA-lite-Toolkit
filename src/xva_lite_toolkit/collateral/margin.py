"""Simplified variation margin mechanics for collateralized exposure analytics."""

from __future__ import annotations

import numpy as np

from xva_lite_toolkit.collateral.models import (
    CollateralAgreementConfig,
    CollateralComparison,
)
from xva_lite_toolkit.exposure import compute_exposure_analytics


def _as_2d_array(values: np.ndarray | list[list[float]]) -> np.ndarray:
    array = np.asarray(values, dtype=float)
    if array.ndim != 2:
        raise ValueError("netting_set_mtm must be a 2D array with shape (n_paths, n_times)")
    return array


def apply_variation_margin(
    netting_set_mtm: np.ndarray | list[list[float]],
    config: CollateralAgreementConfig,
) -> tuple[np.ndarray, np.ndarray]:
    """Apply simplified one-way variation margin to a netting-set MtM matrix.

    Collateral is called on dates ``t`` such that ``t % call_interval_steps == 0``.
    On call dates, the target collateral equals ``max(MtM - threshold, 0)``.
    If the transfer needed to reach that target is smaller than the minimum transfer
    amount, the existing collateral balance is left unchanged.
    """

    config.validate()
    mtm = _as_2d_array(netting_set_mtm)
    n_paths, n_times = mtm.shape

    collateral_balance = np.zeros_like(mtm)
    current_balance = np.full(n_paths, config.initial_collateral, dtype=float)

    for time_index in range(n_times):
        if time_index % config.call_interval_steps == 0:
            required_collateral = np.maximum(mtm[:, time_index] - config.threshold, 0.0)
            transfer = required_collateral - current_balance
            transfer_mask = np.abs(transfer) >= config.minimum_transfer_amount
            current_balance = np.where(transfer_mask, required_collateral, current_balance)
        collateral_balance[:, time_index] = current_balance

    collateralized_mtm = mtm - collateral_balance
    return collateral_balance, collateralized_mtm


def compute_collateralized_exposure_analytics(
    netting_set_mtm: np.ndarray | list[list[float]],
    time_grid: np.ndarray | list[float],
    config: CollateralAgreementConfig,
    confidence_levels: tuple[float, ...] = (0.95, 0.99),
) -> CollateralComparison:
    """Compare collateralized and uncollateralized exposure analytics on a netting set."""

    mtm = _as_2d_array(netting_set_mtm)
    collateral_balance, collateralized_mtm = apply_variation_margin(mtm, config)

    comparison = CollateralComparison(
        config=config,
        time_grid=np.asarray(time_grid, dtype=float),
        netting_set_mtm=mtm,
        collateral_balance=collateral_balance,
        collateralized_mtm=collateralized_mtm,
        uncollateralized_analytics=compute_exposure_analytics(
            mtm,
            time_grid,
            confidence_levels=confidence_levels,
        ),
        collateralized_analytics=compute_exposure_analytics(
            collateralized_mtm,
            time_grid,
            confidence_levels=confidence_levels,
        ),
    )
    comparison.validate()
    return comparison

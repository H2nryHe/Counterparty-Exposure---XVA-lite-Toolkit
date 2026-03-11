"""Typed containers for simplified collateralized exposure analysis."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from xva_lite_toolkit.exposure.models import ExposureAnalytics

FloatArray = NDArray[np.float64]


@dataclass(frozen=True)
class CollateralAgreementConfig:
    """Simplified one-way variation margin settings.

    Simplifications:
    - collateral is computed on the netting-set MtM only
    - only received variation margin is modeled; no initial margin
    - margin calls occur on a fixed step interval and are assumed effective immediately
    - threshold is unsecured positive MtM allowed before collateral is called
    - minimum transfer amount applies to both calls and collateral returns
    - no disputes, haircuts, MPOR, or settlement lag are modeled
    """

    threshold: float = 0.0
    minimum_transfer_amount: float = 0.0
    call_interval_steps: int = 1
    initial_collateral: float = 0.0

    def validate(self) -> None:
        if self.threshold < 0.0:
            raise ValueError("threshold must be non-negative")
        if self.minimum_transfer_amount < 0.0:
            raise ValueError("minimum_transfer_amount must be non-negative")
        if self.call_interval_steps <= 0:
            raise ValueError("call_interval_steps must be a positive integer")
        if self.initial_collateral < 0.0:
            raise ValueError("initial_collateral must be non-negative")


@dataclass(frozen=True)
class CollateralComparison:
    """Comparison between uncollateralized and collateralized netting-set exposure."""

    config: CollateralAgreementConfig
    time_grid: FloatArray
    netting_set_mtm: FloatArray
    collateral_balance: FloatArray
    collateralized_mtm: FloatArray
    uncollateralized_analytics: ExposureAnalytics
    collateralized_analytics: ExposureAnalytics

    def validate(self) -> None:
        if self.netting_set_mtm.ndim != 2:
            raise ValueError("netting_set_mtm must be 2D with shape (n_paths, n_times)")
        expected_shape = self.netting_set_mtm.shape
        if self.time_grid.shape != (expected_shape[1],):
            raise ValueError("time_grid length must match the number of time points")
        if self.collateral_balance.shape != expected_shape:
            raise ValueError("collateral_balance must have the same shape as netting_set_mtm")
        if self.collateralized_mtm.shape != expected_shape:
            raise ValueError("collateralized_mtm must have the same shape as netting_set_mtm")

    @property
    def average_collateral_balance(self) -> FloatArray:
        return np.mean(self.collateral_balance, axis=0)

    @property
    def ee_reduction(self) -> FloatArray:
        return self.uncollateralized_analytics.ee - self.collateralized_analytics.ee

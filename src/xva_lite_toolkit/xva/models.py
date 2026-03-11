"""Typed containers for simplified unilateral CVA-style analytics."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


@dataclass(frozen=True)
class FlatCreditCurveConfig:
    """Flat credit and discount curve assumptions for unilateral CVA.

    Simplifications:
    - flat hazard rate and flat discount rate
    - independence between exposure and counterparty default timing
    - unilateral setup only; own default and funding effects are omitted
    - no wrong-way risk, basis, stochastic credit, or settlement lag
    """

    hazard_rate: float
    recovery_rate: float
    discount_rate: float = 0.0

    def validate(self) -> None:
        if self.hazard_rate < 0.0:
            raise ValueError("hazard_rate must be non-negative")
        if self.discount_rate < 0.0:
            raise ValueError("discount_rate must be non-negative")
        if self.recovery_rate < 0.0 or self.recovery_rate > 1.0:
            raise ValueError("recovery_rate must lie between 0 and 1")

    @property
    def loss_given_default(self) -> float:
        return 1.0 - self.recovery_rate


@dataclass(frozen=True)
class CVAResult:
    """Scenario-level unilateral CVA result."""

    scenario: str
    time_grid: FloatArray
    ee: FloatArray
    discount_factors: FloatArray
    incremental_default_probabilities: FloatArray
    discounted_ee: FloatArray
    contributions: FloatArray
    cva: float

    def validate(self) -> None:
        n_times = self.time_grid.shape[0]
        expected_shape = (n_times,)
        for name, values in {
            "ee": self.ee,
            "discount_factors": self.discount_factors,
            "incremental_default_probabilities": self.incremental_default_probabilities,
            "discounted_ee": self.discounted_ee,
            "contributions": self.contributions,
        }.items():
            if values.shape != expected_shape:
                raise ValueError(f"{name} must have shape {expected_shape}")


@dataclass(frozen=True)
class CVAComparison:
    """Comparison of unilateral CVA across exposure-mitigation scenarios."""

    credit_config: FlatCreditCurveConfig
    scenario_results: dict[str, CVAResult]

    def validate(self) -> None:
        if not self.scenario_results:
            raise ValueError("scenario_results must contain at least one scenario")
        base_length = next(iter(self.scenario_results.values())).time_grid.shape[0]
        for scenario, result in self.scenario_results.items():
            result.validate()
            if result.time_grid.shape[0] != base_length:
                raise ValueError(f"scenario {scenario} has inconsistent time grid length")

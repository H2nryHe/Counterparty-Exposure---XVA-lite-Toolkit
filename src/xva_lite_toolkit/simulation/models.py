"""Typed inputs and outputs for market-factor simulation."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


@dataclass(frozen=True)
class GBMSimulationConfig:
    """Configuration for a geometric Brownian motion path simulation."""

    spot: float
    drift: float
    volatility: float
    horizon_years: float
    n_paths: int
    n_steps: int
    seed: int | None = None

    def validate(self) -> None:
        if self.spot <= 0.0:
            raise ValueError("spot must be positive")
        if self.volatility < 0.0:
            raise ValueError("volatility must be non-negative")
        if self.horizon_years <= 0.0:
            raise ValueError("horizon_years must be positive")
        if self.n_paths <= 0:
            raise ValueError("n_paths must be positive")
        if self.n_steps <= 0:
            raise ValueError("n_steps must be positive")

    @property
    def dt(self) -> float:
        return self.horizon_years / self.n_steps

    @property
    def time_grid(self) -> FloatArray:
        return np.linspace(0.0, self.horizon_years, self.n_steps + 1, dtype=float)


@dataclass(frozen=True)
class SimulationResult:
    """Container for simulated paths and associated metadata."""

    config: GBMSimulationConfig
    time_grid: FloatArray
    paths: FloatArray

    def validate(self) -> None:
        expected_shape = (self.config.n_paths, self.config.n_steps + 1)
        if self.paths.shape != expected_shape:
            raise ValueError(
                f"paths shape {self.paths.shape} does not match expected {expected_shape}"
            )
        if self.time_grid.shape != (self.config.n_steps + 1,):
            raise ValueError("time_grid shape does not match n_steps + 1")

    @property
    def terminal_values(self) -> FloatArray:
        return self.paths[:, -1]

    def sample_statistics(self) -> dict[str, int | float]:
        terminal = self.terminal_values
        return {
            "spot": float(self.config.spot),
            "drift": float(self.config.drift),
            "volatility": float(self.config.volatility),
            "horizon_years": float(self.config.horizon_years),
            "n_paths": int(self.config.n_paths),
            "n_steps": int(self.config.n_steps),
            "terminal_mean": float(np.mean(terminal)),
            "terminal_std": float(np.std(terminal, ddof=1)),
            "terminal_min": float(np.min(terminal)),
            "terminal_max": float(np.max(terminal)),
        }

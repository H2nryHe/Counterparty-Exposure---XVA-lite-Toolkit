"""Vectorized geometric Brownian motion simulation."""

from __future__ import annotations

import numpy as np

from xva_lite_toolkit.simulation.models import GBMSimulationConfig, SimulationResult


def simulate_gbm_paths(config: GBMSimulationConfig) -> SimulationResult:
    """Simulate GBM paths with shape ``(n_paths, n_steps + 1)``.

    The first column is the initial spot at time zero.
    """

    config.validate()
    rng = np.random.default_rng(config.seed)

    shocks = rng.standard_normal(size=(config.n_paths, config.n_steps))
    drift_term = (config.drift - 0.5 * config.volatility**2) * config.dt
    diffusion_term = config.volatility * np.sqrt(config.dt) * shocks
    log_returns = drift_term + diffusion_term

    log_paths = np.concatenate(
        [
            np.zeros((config.n_paths, 1), dtype=float),
            np.cumsum(log_returns, axis=1, dtype=float),
        ],
        axis=1,
    )
    paths = config.spot * np.exp(log_paths)

    result = SimulationResult(
        config=config,
        time_grid=config.time_grid,
        paths=paths,
    )
    result.validate()
    return result

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from xva_lite_toolkit.simulation import (
    GBMSimulationConfig,
    load_gbm_config,
    save_path_plot,
    save_path_snapshot,
    simulate_gbm_paths,
)


def test_gbm_simulation_shape_and_time_zero_spot() -> None:
    config = GBMSimulationConfig(
        spot=100.0,
        drift=0.01,
        volatility=0.2,
        horizon_years=1.0,
        n_paths=128,
        n_steps=12,
        seed=123,
    )

    result = simulate_gbm_paths(config)

    assert result.paths.shape == (128, 13)
    assert result.time_grid.shape == (13,)
    assert np.allclose(result.paths[:, 0], 100.0)


def test_gbm_simulation_is_reproducible_with_seed() -> None:
    config = GBMSimulationConfig(
        spot=95.0,
        drift=0.02,
        volatility=0.25,
        horizon_years=2.0,
        n_paths=64,
        n_steps=10,
        seed=99,
    )

    first = simulate_gbm_paths(config)
    second = simulate_gbm_paths(config)

    assert np.allclose(first.paths, second.paths)


def test_zero_volatility_produces_deterministic_growth() -> None:
    config = GBMSimulationConfig(
        spot=80.0,
        drift=0.05,
        volatility=0.0,
        horizon_years=1.5,
        n_paths=4,
        n_steps=6,
        seed=1,
    )

    result = simulate_gbm_paths(config)
    expected_path = config.spot * np.exp(config.drift * result.time_grid)

    assert np.allclose(result.paths, np.tile(expected_path, (config.n_paths, 1)))


def test_invalid_simulation_config_raises() -> None:
    config = GBMSimulationConfig(
        spot=100.0,
        drift=0.02,
        volatility=-0.1,
        horizon_years=1.0,
        n_paths=10,
        n_steps=5,
        seed=42,
    )

    with pytest.raises(ValueError, match="volatility must be non-negative"):
        simulate_gbm_paths(config)


def test_yaml_loading_and_artifact_exports(tmp_path) -> None:
    config_path = tmp_path / "simulation.yaml"
    config_path.write_text(
        "\n".join(
            [
                "simulation:",
                "  model: gbm",
                "  spot: 100.0",
                "  drift: 0.03",
                "  volatility: 0.2",
                "  horizon_years: 1.0",
                "  n_paths: 16",
                "  n_steps: 8",
                "  seed: 11",
            ]
        ),
        encoding="utf-8",
    )

    config = load_gbm_config(config_path)
    result = simulate_gbm_paths(config)

    snapshot_path = save_path_snapshot(result, tmp_path / "paths.csv", max_paths=5)
    figure_path = save_path_plot(result, tmp_path / "paths.png", max_paths=5)

    snapshot = pd.read_csv(snapshot_path)
    assert snapshot.shape == (5, 10)
    assert "path_id" in snapshot.columns
    assert figure_path.exists()

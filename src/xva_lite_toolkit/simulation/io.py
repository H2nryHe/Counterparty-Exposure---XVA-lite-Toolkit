"""Configuration loading and artifact export helpers."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import yaml

from xva_lite_toolkit.simulation.models import GBMSimulationConfig, SimulationResult


def load_gbm_config(path: str | Path) -> GBMSimulationConfig:
    """Load a GBM simulation config from a YAML file."""

    config_path = Path(path)
    with config_path.open("r", encoding="utf-8") as handle:
        payload = yaml.safe_load(handle) or {}

    simulation = payload.get("simulation", {})
    if simulation.get("model") != "gbm":
        raise ValueError("simulation.model must be 'gbm'")

    return GBMSimulationConfig(
        spot=float(simulation["spot"]),
        drift=float(simulation["drift"]),
        volatility=float(simulation["volatility"]),
        horizon_years=float(simulation["horizon_years"]),
        n_paths=int(simulation["n_paths"]),
        n_steps=int(simulation["n_steps"]),
        seed=simulation.get("seed"),
    )


def save_path_snapshot(
    result: SimulationResult,
    output_path: str | Path,
    max_paths: int = 25,
) -> Path:
    """Persist a small subset of simulated paths to CSV for inspection."""

    snapshot_path = Path(output_path)
    snapshot_path.parent.mkdir(parents=True, exist_ok=True)

    n_rows = min(max_paths, result.paths.shape[0])
    frame = pd.DataFrame(
        result.paths[:n_rows],
        columns=[f"t_{i:02d}" for i in range(result.paths.shape[1])],
    )
    frame.insert(0, "path_id", range(n_rows))
    frame.to_csv(snapshot_path, index=False)
    return snapshot_path

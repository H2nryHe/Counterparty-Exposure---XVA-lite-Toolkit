"""Shared helpers for config-driven example generation."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import yaml


def load_yaml_payload(path: str | Path) -> dict:
    """Load a YAML payload from disk."""

    config_path = Path(path)
    with config_path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def illustrative_forward_mtm(
    underlying_paths: np.ndarray,
    time_grid: np.ndarray,
    strike: float,
    discount_rate: float,
    notional: float,
) -> np.ndarray:
    """Build a transparent forward-style MtM matrix for portfolio examples.

    This helper exists only to support the reporting and integration examples until
    a dedicated trade valuation layer is implemented under ``src/xva_lite_toolkit/trades``.
    """

    time_to_maturity = time_grid[-1] - time_grid
    discounted_strike = strike * np.exp(-discount_rate * time_to_maturity)
    return notional * (underlying_paths - discounted_strike[None, :])


def build_trade_mtm_map(
    trade_specs: list[dict],
    underlying_paths: np.ndarray,
    time_grid: np.ndarray,
) -> dict[str, np.ndarray]:
    """Build a trade-id keyed MtM map from simple forward-style trade specs."""

    return {
        trade["id"]: illustrative_forward_mtm(
            underlying_paths=underlying_paths,
            time_grid=time_grid,
            strike=float(trade["strike"]),
            discount_rate=float(trade["discount_rate"]),
            notional=float(trade["notional"]),
        )
        for trade in trade_specs
    }

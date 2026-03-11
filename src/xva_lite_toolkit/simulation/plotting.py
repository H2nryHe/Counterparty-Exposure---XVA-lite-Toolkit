"""Plotting helpers for simulation diagnostics."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from xva_lite_toolkit.simulation.models import SimulationResult


def save_path_plot(
    result: SimulationResult,
    output_path: str | Path,
    max_paths: int = 30,
) -> Path:
    """Save a line plot of a subset of simulated paths."""

    figure_path = Path(output_path)
    figure_path.parent.mkdir(parents=True, exist_ok=True)

    n_lines = min(max_paths, result.paths.shape[0])
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(result.time_grid, result.paths[:n_lines].T, linewidth=1.0, alpha=0.8)
    ax.set_title("GBM Simulated Equity Paths")
    ax.set_xlabel("Time (years)")
    ax.set_ylabel("Underlying level")
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    fig.savefig(figure_path, dpi=150)
    plt.close(fig)
    return figure_path

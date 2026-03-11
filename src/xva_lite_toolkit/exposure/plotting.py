"""Plotting helpers for expected exposure profiles."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from xva_lite_toolkit.exposure.models import ExposureAnalytics


def save_exposure_profile_plot(
    analytics: ExposureAnalytics,
    output_path: str | Path,
) -> Path:
    """Save a report-ready plot of EE and PFE profiles."""

    figure_path = Path(output_path)
    figure_path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(analytics.time_grid, analytics.ee, label="EE", linewidth=2.2)
    for level, values in sorted(analytics.pfe.items()):
        ax.plot(
            analytics.time_grid,
            values,
            label=f"PFE {int(level * 100)}%",
            linewidth=1.8,
            linestyle="--",
        )
    ax.set_title("Future Exposure Profile")
    ax.set_xlabel("Time (years)")
    ax.set_ylabel("Exposure")
    ax.grid(True, alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(figure_path, dpi=150)
    plt.close(fig)
    return figure_path

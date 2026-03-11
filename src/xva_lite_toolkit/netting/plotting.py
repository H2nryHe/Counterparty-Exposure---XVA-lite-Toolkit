"""Plotting helpers for visualizing netting benefits."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from xva_lite_toolkit.netting.models import NettingSetComparison


def save_netting_impact_plot(
    comparison: NettingSetComparison,
    output_path: str | Path,
    pfe_level: float = 0.95,
) -> Path:
    """Save a plot comparing standalone and netted EE and PFE profiles."""

    figure_path = Path(output_path)
    figure_path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(
        comparison.time_grid,
        comparison.standalone_ee_sum,
        label="Standalone EE Sum",
        linewidth=2.2,
    )
    ax.plot(
        comparison.time_grid,
        comparison.netted_analytics.ee,
        label="Netted EE",
        linewidth=2.2,
    )
    ax.fill_between(
        comparison.time_grid,
        comparison.netted_analytics.ee,
        comparison.standalone_ee_sum,
        alpha=0.2,
        label="EE Netting Benefit",
    )
    if pfe_level in comparison.netted_analytics.pfe:
        standalone_pfe = sum(
            analytics.pfe[pfe_level] for analytics in comparison.standalone_analytics.values()
        )
        ax.plot(
            comparison.time_grid,
            standalone_pfe,
            label=f"Standalone PFE {int(pfe_level * 100)}% Sum",
            linewidth=1.6,
            linestyle="--",
        )
        ax.plot(
            comparison.time_grid,
            comparison.netted_analytics.pfe[pfe_level],
            label=f"Netted PFE {int(pfe_level * 100)}%",
            linewidth=1.6,
            linestyle="--",
        )
    ax.set_title("Netting Impact on Future Exposure")
    ax.set_xlabel("Time (years)")
    ax.set_ylabel("Exposure")
    ax.grid(True, alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(figure_path, dpi=150)
    plt.close(fig)
    return figure_path

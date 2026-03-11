"""Plotting helpers for collateralized exposure comparisons."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from xva_lite_toolkit.collateral.models import CollateralComparison


def save_collateral_impact_plot(
    comparison: CollateralComparison,
    output_path: str | Path,
    pfe_level: float = 0.95,
) -> Path:
    """Save a report-ready plot comparing collateralized and uncollateralized exposure."""

    figure_path = Path(output_path)
    figure_path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(
        comparison.time_grid,
        comparison.uncollateralized_analytics.ee,
        label="Uncollateralized EE",
        linewidth=2.2,
    )
    ax.plot(
        comparison.time_grid,
        comparison.collateralized_analytics.ee,
        label="Collateralized EE",
        linewidth=2.2,
    )
    ax.fill_between(
        comparison.time_grid,
        comparison.collateralized_analytics.ee,
        comparison.uncollateralized_analytics.ee,
        alpha=0.2,
        label="EE Collateral Benefit",
    )
    if pfe_level in comparison.uncollateralized_analytics.pfe:
        ax.plot(
            comparison.time_grid,
            comparison.uncollateralized_analytics.pfe[pfe_level],
            label=f"Uncollateralized PFE {int(pfe_level * 100)}%",
            linewidth=1.6,
            linestyle="--",
        )
        ax.plot(
            comparison.time_grid,
            comparison.collateralized_analytics.pfe[pfe_level],
            label=f"Collateralized PFE {int(pfe_level * 100)}%",
            linewidth=1.6,
            linestyle="--",
        )

    collateral_axis = ax.twinx()
    collateral_axis.plot(
        comparison.time_grid,
        comparison.average_collateral_balance,
        label="Average Collateral Balance",
        linewidth=1.5,
        color="black",
        alpha=0.65,
    )
    collateral_axis.set_ylabel("Average Collateral Balance")

    lines, labels = ax.get_legend_handles_labels()
    lines2, labels2 = collateral_axis.get_legend_handles_labels()
    ax.legend(lines + lines2, labels + labels2, loc="upper left")
    ax.set_title("Collateral Impact on Future Exposure")
    ax.set_xlabel("Time (years)")
    ax.set_ylabel("Exposure")
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    fig.savefig(figure_path, dpi=150)
    plt.close(fig)
    return figure_path

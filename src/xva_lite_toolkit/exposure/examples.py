"""Generate example exposure outputs for the repository report artifacts."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from xva_lite_toolkit.exposure import (
    build_exposure_profile_table,
    build_exposure_summary_table,
    compute_exposure_analytics,
    save_exposure_profile_plot,
)
from xva_lite_toolkit.simulation import load_gbm_config, simulate_gbm_paths
from xva_lite_toolkit.utils import illustrative_forward_mtm, load_yaml_payload


def generate_example_outputs(config_path: str | Path) -> dict[str, Path]:
    """Generate report-ready EE/EPE/PFE outputs from a GBM-driven example."""

    repo_root = Path(__file__).resolve().parents[3]
    payload = load_yaml_payload(config_path)

    simulation_config_path = repo_root / payload["simulation_config"]
    simulation_config = load_gbm_config(simulation_config_path)
    simulation_result = simulate_gbm_paths(simulation_config)

    trade = payload["trade"]
    exposure_config = payload["exposure"]
    mtm = illustrative_forward_mtm(
        underlying_paths=simulation_result.paths,
        time_grid=simulation_result.time_grid,
        strike=float(trade["strike"]),
        discount_rate=float(trade["discount_rate"]),
        notional=float(trade.get("notional", 1.0)),
    )
    analytics = compute_exposure_analytics(
        mtm=mtm,
        time_grid=simulation_result.time_grid,
        confidence_levels=exposure_config.get("pfe_levels", [0.95, 0.99]),
    )

    profile_path = repo_root / "reports" / "tables" / "exposure_profile.csv"
    summary_path = repo_root / "reports" / "tables" / "exposure_summary.csv"
    figure_path = repo_root / "reports" / "figures" / "exposure_profile.png"

    profile_path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(build_exposure_profile_table(analytics)).to_csv(profile_path, index=False)
    pd.DataFrame(build_exposure_summary_table(analytics)).to_csv(summary_path, index=False)
    save_exposure_profile_plot(analytics, figure_path)

    return {
        "profile": profile_path,
        "summary": summary_path,
        "figure": figure_path,
    }


def main() -> None:
    repo_root = Path(__file__).resolve().parents[3]
    generate_example_outputs(repo_root / "configs" / "exposure_example.yaml")


if __name__ == "__main__":
    main()

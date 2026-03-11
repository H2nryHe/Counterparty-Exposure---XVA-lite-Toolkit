"""Generate example netting-set comparison outputs."""

from __future__ import annotations

from pathlib import Path

from xva_lite_toolkit.netting import (
    build_netting_profile_table,
    build_netting_summary_table,
    build_trade_summary_table,
    compute_netting_set_analytics,
    save_netting_impact_plot,
)
from xva_lite_toolkit.simulation import load_gbm_config, simulate_gbm_paths
from xva_lite_toolkit.utils import build_trade_mtm_map, load_yaml_payload


def generate_example_outputs(config_path: str | Path) -> dict[str, Path]:
    """Generate report-ready netting comparison artifacts."""

    repo_root = Path(__file__).resolve().parents[3]
    payload = load_yaml_payload(config_path)

    simulation_config = load_gbm_config(repo_root / payload["simulation_config"])
    simulation_result = simulate_gbm_paths(simulation_config)

    trade_mtm = build_trade_mtm_map(
        trade_specs=payload["trades"],
        underlying_paths=simulation_result.paths,
        time_grid=simulation_result.time_grid,
    )

    comparison = compute_netting_set_analytics(
        trade_mtm=trade_mtm,
        time_grid=simulation_result.time_grid,
        confidence_levels=payload.get("exposure", {}).get("pfe_levels", [0.95, 0.99]),
    )

    profile_path = repo_root / "reports" / "tables" / "netting_profile.csv"
    summary_path = repo_root / "reports" / "tables" / "netting_summary.csv"
    trade_summary_path = repo_root / "reports" / "tables" / "netting_trade_summary.csv"
    figure_path = repo_root / "reports" / "figures" / "netting_impact.png"

    build_netting_profile_table(comparison).to_csv(profile_path, index=False)
    build_netting_summary_table(comparison).to_csv(summary_path, index=False)
    build_trade_summary_table(comparison).to_csv(trade_summary_path, index=False)
    save_netting_impact_plot(
        comparison,
        figure_path,
        pfe_level=float(payload.get("plotting", {}).get("pfe_level", 0.95)),
    )

    return {
        "profile": profile_path,
        "summary": summary_path,
        "trade_summary": trade_summary_path,
        "figure": figure_path,
    }


def main() -> None:
    repo_root = Path(__file__).resolve().parents[3]
    generate_example_outputs(repo_root / "configs" / "netting_example.yaml")


if __name__ == "__main__":
    main()

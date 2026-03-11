"""Generate example collateralized exposure outputs."""

from __future__ import annotations

from pathlib import Path

from xva_lite_toolkit.collateral import (
    CollateralAgreementConfig,
    build_collateral_profile_table,
    build_collateral_summary_table,
    compute_collateralized_exposure_analytics,
    save_collateral_impact_plot,
)
from xva_lite_toolkit.netting import aggregate_netting_set_mtm
from xva_lite_toolkit.simulation import load_gbm_config, simulate_gbm_paths
from xva_lite_toolkit.utils import build_trade_mtm_map, load_yaml_payload


def generate_example_outputs(config_path: str | Path) -> dict[str, Path]:
    """Generate report-ready collateralized exposure comparison artifacts."""

    repo_root = Path(__file__).resolve().parents[3]
    payload = load_yaml_payload(config_path)
    portfolio = load_yaml_payload(repo_root / payload["portfolio_config"])

    simulation_config = load_gbm_config(repo_root / payload["simulation_config"])
    simulation_result = simulate_gbm_paths(simulation_config)

    trade_mtm = build_trade_mtm_map(
        trade_specs=portfolio["trades"],
        underlying_paths=simulation_result.paths,
        time_grid=simulation_result.time_grid,
    )
    netting_set_mtm = aggregate_netting_set_mtm(trade_mtm)

    collateral_config = CollateralAgreementConfig(
        threshold=float(payload["collateral"]["threshold"]),
        minimum_transfer_amount=float(payload["collateral"]["minimum_transfer_amount"]),
        call_interval_steps=int(payload["collateral"]["call_interval_steps"]),
        initial_collateral=float(payload["collateral"].get("initial_collateral", 0.0)),
    )
    comparison = compute_collateralized_exposure_analytics(
        netting_set_mtm=netting_set_mtm,
        time_grid=simulation_result.time_grid,
        config=collateral_config,
        confidence_levels=tuple(payload.get("exposure", {}).get("pfe_levels", [0.95, 0.99])),
    )

    profile_path = repo_root / "reports" / "tables" / "collateral_profile.csv"
    summary_path = repo_root / "reports" / "tables" / "collateral_summary.csv"
    figure_path = repo_root / "reports" / "figures" / "collateral_impact.png"

    build_collateral_profile_table(comparison).to_csv(profile_path, index=False)
    build_collateral_summary_table(comparison).to_csv(summary_path, index=False)
    save_collateral_impact_plot(
        comparison,
        figure_path,
        pfe_level=float(payload.get("plotting", {}).get("pfe_level", 0.95)),
    )

    return {
        "profile": profile_path,
        "summary": summary_path,
        "figure": figure_path,
    }


def main() -> None:
    repo_root = Path(__file__).resolve().parents[3]
    generate_example_outputs(repo_root / "configs" / "collateral_example.yaml")


if __name__ == "__main__":
    main()

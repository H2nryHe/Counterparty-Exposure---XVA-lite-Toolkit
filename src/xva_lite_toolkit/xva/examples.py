"""Generate example unilateral CVA-style outputs."""

from __future__ import annotations

from pathlib import Path

from xva_lite_toolkit.collateral import (
    CollateralAgreementConfig,
    compute_collateralized_exposure_analytics,
)
from xva_lite_toolkit.netting import compute_netting_set_analytics
from xva_lite_toolkit.simulation import load_gbm_config, simulate_gbm_paths
from xva_lite_toolkit.utils import build_trade_mtm_map, load_yaml_payload
from xva_lite_toolkit.xva import (
    FlatCreditCurveConfig,
    build_cva_comparison_table,
    build_cva_interpretation_markdown,
    build_cva_profile_table,
    compute_cva_comparison,
)


def generate_example_outputs(config_path: str | Path) -> dict[str, Path]:
    """Generate scenario comparison outputs for simplified unilateral CVA."""

    repo_root = Path(__file__).resolve().parents[3]
    payload = load_yaml_payload(config_path)
    portfolio = load_yaml_payload(repo_root / payload["portfolio_config"])
    collateral_payload = load_yaml_payload(repo_root / payload["collateral_config"])

    simulation_config = load_gbm_config(repo_root / payload["simulation_config"])
    simulation_result = simulate_gbm_paths(simulation_config)

    trade_mtm = build_trade_mtm_map(
        trade_specs=portfolio["trades"],
        underlying_paths=simulation_result.paths,
        time_grid=simulation_result.time_grid,
    )

    netting_comparison = compute_netting_set_analytics(
        trade_mtm=trade_mtm,
        time_grid=simulation_result.time_grid,
        confidence_levels=tuple(payload.get("exposure", {}).get("pfe_levels", [0.95, 0.99])),
    )

    collateral_config = CollateralAgreementConfig(
        threshold=float(collateral_payload["collateral"]["threshold"]),
        minimum_transfer_amount=float(collateral_payload["collateral"]["minimum_transfer_amount"]),
        call_interval_steps=int(collateral_payload["collateral"]["call_interval_steps"]),
        initial_collateral=float(collateral_payload["collateral"].get("initial_collateral", 0.0)),
    )
    collateral_comparison = compute_collateralized_exposure_analytics(
        netting_set_mtm=netting_comparison.netted_analytics.mtm,
        time_grid=simulation_result.time_grid,
        config=collateral_config,
        confidence_levels=tuple(payload.get("exposure", {}).get("pfe_levels", [0.95, 0.99])),
    )

    credit_config = FlatCreditCurveConfig(
        hazard_rate=float(payload["credit"]["hazard_rate"]),
        recovery_rate=float(payload["credit"]["recovery_rate"]),
        discount_rate=float(payload["credit"]["discount_rate"]),
    )
    cva_comparison = compute_cva_comparison(
        ee_by_scenario={
            "unnetted": sum(
                analytics.ee for analytics in netting_comparison.standalone_analytics.values()
            ),
            "netted": netting_comparison.netted_analytics.ee,
            "collateralized": collateral_comparison.collateralized_analytics.ee,
        },
        time_grid=simulation_result.time_grid,
        credit_config=credit_config,
    )

    comparison_path = repo_root / "reports" / "tables" / "cva_comparison.csv"
    profile_path = repo_root / "reports" / "tables" / "cva_profile.csv"
    interpretation_path = repo_root / "reports" / "cva_interpretation.md"

    build_cva_comparison_table(cva_comparison).to_csv(comparison_path, index=False)
    build_cva_profile_table(cva_comparison).to_csv(profile_path, index=False)
    interpretation_path.write_text(
        build_cva_interpretation_markdown(cva_comparison),
        encoding="utf-8",
    )

    return {
        "comparison": comparison_path,
        "profile": profile_path,
        "interpretation": interpretation_path,
    }


def main() -> None:
    repo_root = Path(__file__).resolve().parents[3]
    generate_example_outputs(repo_root / "configs" / "xva_example.yaml")


if __name__ == "__main__":
    main()

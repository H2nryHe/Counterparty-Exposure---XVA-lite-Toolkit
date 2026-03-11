"""Reporting helpers for unilateral CVA-style analytics."""

from __future__ import annotations

import pandas as pd

from xva_lite_toolkit.xva.models import CVAComparison


def build_cva_comparison_table(comparison: CVAComparison) -> pd.DataFrame:
    """Build a scenario-level comparison table for unilateral CVA."""

    baseline = comparison.scenario_results.get("unnetted")
    baseline_cva = baseline.cva if baseline is not None else None

    rows = []
    for scenario, result in comparison.scenario_results.items():
        row = {
            "scenario": scenario,
            "cva": result.cva,
            "peak_ee": float(result.ee.max()),
            "final_ee": float(result.ee[-1]),
            "max_discounted_ee": float(result.discounted_ee.max()),
            "max_contribution": float(result.contributions.max()),
        }
        if baseline_cva is not None:
            row["cva_reduction_vs_unnetted"] = baseline_cva - result.cva
            row["cva_reduction_pct_vs_unnetted"] = (
                0.0 if baseline_cva == 0.0 else (baseline_cva - result.cva) / baseline_cva
            )
        rows.append(row)
    return pd.DataFrame(rows)


def build_cva_profile_table(comparison: CVAComparison) -> pd.DataFrame:
    """Build a time-series table of discounted EE and CVA contributions."""

    first_result = next(iter(comparison.scenario_results.values()))
    profile: dict[str, object] = {
        "time_years": first_result.time_grid,
        "discount_factor": first_result.discount_factors,
        "incremental_default_probability": first_result.incremental_default_probabilities,
    }
    for scenario, result in comparison.scenario_results.items():
        profile[f"{scenario}_ee"] = result.ee
        profile[f"{scenario}_discounted_ee"] = result.discounted_ee
        profile[f"{scenario}_cva_contribution"] = result.contributions
    return pd.DataFrame(profile)


def build_cva_interpretation_markdown(comparison: CVAComparison) -> str:
    """Build a concise markdown interpretation of the CVA comparison."""

    table = build_cva_comparison_table(comparison).set_index("scenario")
    unnetted = table.loc["unnetted", "cva"] if "unnetted" in table.index else None
    netted = table.loc["netted", "cva"] if "netted" in table.index else None
    collateralized = table.loc["collateralized", "cva"] if "collateralized" in table.index else None

    netting_reduction = 0.0
    collateral_reduction = 0.0
    if unnetted not in (None, 0.0) and netted is not None:
        netting_reduction = (unnetted - netted) / unnetted
    if netted not in (None, 0.0) and collateralized is not None:
        collateral_reduction = (netted - collateralized) / netted

    lines = [
        "# Simplified Unilateral CVA Interpretation",
        "",
        "Formula used:",
        "`CVA ~= (1 - R) * sum_i DF(t_i) * EE(t_i) * DeltaPD_i`",
        "",
        "Assumptions:",
        "- Exposure and counterparty default are assumed independent.",
        "- Hazard rate and discount rate are flat and deterministic.",
        (
            "- The framework is unilateral only and omits own default, funding, "
            "capital, and FVA/DVA effects."
        ),
        "- wrong-way risk, MPOR, collateral disputes, and settlement frictions are omitted.",
        "",
        "Interpretation:",
    ]
    if unnetted is not None and netted is not None:
        lines.append(
            (
                f"- Netting reduces CVA from {unnetted:.4f} to {netted:.4f}, "
                f"a reduction of about {netting_reduction:.1%}, because "
                "offsetting positive and negative trade MtMs are aggregated "
                "before exposure clipping."
            )
        )
    if netted is not None and collateralized is not None:
        lines.append(
            (
                f"- Collateral reduces CVA further from {netted:.4f} to "
                f"{collateralized:.4f}, a reduction of about "
                f"{collateral_reduction:.1%}, by cutting the residual netted EE "
                "that survives after threshold, MTA, and call-frequency "
                "frictions."
            )
        )
    lines.append(
        (
            "- Differences across scenarios are driven entirely by the EE profile "
            "under shared credit and discount assumptions, so the comparison "
            "isolates exposure mitigation rather than credit calibration changes."
        )
    )
    return "\n".join(lines) + "\n"

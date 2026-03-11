"""Tabular reporting helpers for collateralized exposure comparisons."""

from __future__ import annotations

import pandas as pd

from xva_lite_toolkit.collateral.models import CollateralComparison


def build_collateral_profile_table(comparison: CollateralComparison) -> pd.DataFrame:
    """Build a time-series comparison of collateralized and uncollateralized exposure."""

    profile = {
        "time_years": comparison.time_grid,
        "avg_collateral_balance": comparison.average_collateral_balance,
        "uncollateralized_ee": comparison.uncollateralized_analytics.ee,
        "collateralized_ee": comparison.collateralized_analytics.ee,
        "ee_reduction": comparison.ee_reduction,
    }
    for level, values in sorted(comparison.uncollateralized_analytics.pfe.items()):
        pfe_key = int(level * 100)
        profile[f"uncollateralized_pfe_{pfe_key}"] = values
        profile[f"collateralized_pfe_{pfe_key}"] = comparison.collateralized_analytics.pfe[level]
        profile[f"pfe_{pfe_key}_reduction"] = (
            values - comparison.collateralized_analytics.pfe[level]
        )
    return pd.DataFrame(profile)


def build_collateral_summary_table(comparison: CollateralComparison) -> pd.DataFrame:
    """Build a one-row summary table showing the impact of collateralization."""

    uncoll_epe = comparison.uncollateralized_analytics.epe
    coll_epe = comparison.collateralized_analytics.epe
    summary = {
        "threshold": comparison.config.threshold,
        "minimum_transfer_amount": comparison.config.minimum_transfer_amount,
        "call_interval_steps": comparison.config.call_interval_steps,
        "uncollateralized_epe": uncoll_epe,
        "collateralized_epe": coll_epe,
        "epe_reduction": uncoll_epe - coll_epe,
        "epe_reduction_pct": 0.0 if uncoll_epe == 0.0 else (uncoll_epe - coll_epe) / uncoll_epe,
        "uncollateralized_max_ee": float(comparison.uncollateralized_analytics.ee.max()),
        "collateralized_max_ee": float(comparison.collateralized_analytics.ee.max()),
        "max_ee_reduction": float(comparison.uncollateralized_analytics.ee.max())
        - float(comparison.collateralized_analytics.ee.max()),
        "peak_avg_collateral_balance": float(comparison.average_collateral_balance.max()),
        "final_avg_collateral_balance": float(comparison.average_collateral_balance[-1]),
    }
    for level, values in sorted(comparison.uncollateralized_analytics.pfe.items()):
        pfe_key = int(level * 100)
        summary[f"uncollateralized_max_pfe_{pfe_key}"] = float(values.max())
        summary[f"collateralized_max_pfe_{pfe_key}"] = float(
            comparison.collateralized_analytics.pfe[level].max()
        )
        summary[f"max_pfe_{pfe_key}_reduction"] = float(values.max()) - float(
            comparison.collateralized_analytics.pfe[level].max()
        )
    return pd.DataFrame([summary])

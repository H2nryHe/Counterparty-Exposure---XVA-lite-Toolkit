"""Tabular reporting helpers for netting-set comparisons."""

from __future__ import annotations

import pandas as pd

from xva_lite_toolkit.netting.models import NettingSetComparison


def build_netting_profile_table(comparison: NettingSetComparison) -> pd.DataFrame:
    """Build a time-series comparison of standalone and netted profiles."""

    profile = {
        "time_years": comparison.time_grid,
        "standalone_ee_sum": comparison.standalone_ee_sum,
        "netted_ee": comparison.netted_analytics.ee,
        "ee_benefit": comparison.ee_benefit,
    }
    for level, standalone_values in sorted(comparison.netted_analytics.pfe.items()):
        pfe_key = int(level * 100)
        profile[f"standalone_pfe_{pfe_key}_sum"] = sum(
            analytics.pfe[level] for analytics in comparison.standalone_analytics.values()
        )
        profile[f"netted_pfe_{pfe_key}"] = standalone_values
        profile[f"pfe_{pfe_key}_benefit"] = (
            profile[f"standalone_pfe_{pfe_key}_sum"] - profile[f"netted_pfe_{pfe_key}"]
        )
    return pd.DataFrame(profile)


def build_trade_summary_table(comparison: NettingSetComparison) -> pd.DataFrame:
    """Summarize standalone exposure contribution by trade."""

    rows = []
    for trade_id, analytics in comparison.standalone_analytics.items():
        rows.append(
            {
                "trade_id": trade_id,
                "epe_standalone": analytics.epe,
                "max_ee_standalone": float(analytics.ee.max()),
                "final_ee_standalone": float(analytics.ee[-1]),
                "max_exposure_observed": float(analytics.exposure.max()),
            }
        )
    return pd.DataFrame(rows)


def build_netting_summary_table(comparison: NettingSetComparison) -> pd.DataFrame:
    """Build a one-row summary table showing the impact of netting."""

    standalone_epe = sum(analytics.epe for analytics in comparison.standalone_analytics.values())
    standalone_max_ee = max(
        float(comparison.standalone_ee_sum.max()),
        0.0,
    )

    summary = {
        "n_trades": len(comparison.standalone_analytics),
        "standalone_epe_sum": standalone_epe,
        "netted_epe": comparison.netted_analytics.epe,
        "epe_reduction": standalone_epe - comparison.netted_analytics.epe,
        "epe_reduction_pct": (
            0.0
            if standalone_epe == 0.0
            else (standalone_epe - comparison.netted_analytics.epe) / standalone_epe
        ),
        "standalone_max_ee_sum": standalone_max_ee,
        "netted_max_ee": float(comparison.netted_analytics.ee.max()),
        "max_ee_reduction": standalone_max_ee - float(comparison.netted_analytics.ee.max()),
    }

    for level, values in sorted(comparison.netted_analytics.pfe.items()):
        pfe_key = int(level * 100)
        standalone_max_pfe = max(
            float(
                sum(
                    analytics.pfe[level] for analytics in comparison.standalone_analytics.values()
                ).max()
            ),
            0.0,
        )
        summary[f"standalone_max_pfe_{pfe_key}_sum"] = standalone_max_pfe
        summary[f"netted_max_pfe_{pfe_key}"] = float(values.max())
        summary[f"max_pfe_{pfe_key}_reduction"] = standalone_max_pfe - float(values.max())
    return pd.DataFrame([summary])

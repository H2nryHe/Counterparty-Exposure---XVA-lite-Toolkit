"""Tabular reporting helpers for exposure analytics."""

from __future__ import annotations

import pandas as pd

from xva_lite_toolkit.exposure.models import ExposureAnalytics


def build_exposure_profile_table(analytics: ExposureAnalytics) -> pd.DataFrame:
    """Build a time-series table of EE and PFE profiles."""

    profile = {
        "time_years": analytics.time_grid,
        "ee": analytics.ee,
    }
    for level, values in sorted(analytics.pfe.items()):
        profile[f"pfe_{int(level * 100)}"] = values
    return pd.DataFrame(profile)


def build_exposure_summary_table(analytics: ExposureAnalytics) -> pd.DataFrame:
    """Build a one-row summary table suitable for markdown reports or README snapshots."""

    summary = {
        "epe": analytics.epe,
        "max_ee": float(analytics.ee.max()),
        "final_ee": float(analytics.ee[-1]),
        "max_exposure_observed": float(analytics.exposure.max()),
    }
    for level, values in sorted(analytics.pfe.items()):
        summary[f"max_pfe_{int(level * 100)}"] = float(values.max())
        summary[f"final_pfe_{int(level * 100)}"] = float(values[-1])
    return pd.DataFrame([summary])

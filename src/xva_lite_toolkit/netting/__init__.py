"""Netting set aggregation logic."""

from xva_lite_toolkit.netting.aggregation import (
    aggregate_netting_set_mtm,
    compute_netting_set_analytics,
)
from xva_lite_toolkit.netting.models import NettingSetComparison
from xva_lite_toolkit.netting.plotting import save_netting_impact_plot
from xva_lite_toolkit.netting.reporting import (
    build_netting_profile_table,
    build_netting_summary_table,
    build_trade_summary_table,
)

__all__ = [
    "NettingSetComparison",
    "aggregate_netting_set_mtm",
    "build_netting_profile_table",
    "build_netting_summary_table",
    "build_trade_summary_table",
    "compute_netting_set_analytics",
    "save_netting_impact_plot",
]

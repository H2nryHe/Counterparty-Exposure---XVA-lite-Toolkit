"""Simplified XVA-style adjustments."""

from xva_lite_toolkit.xva.metrics import (
    compute_cva_comparison,
    compute_discount_factors,
    compute_incremental_default_probabilities,
    compute_unilateral_cva,
)
from xva_lite_toolkit.xva.models import CVAComparison, CVAResult, FlatCreditCurveConfig
from xva_lite_toolkit.xva.reporting import (
    build_cva_comparison_table,
    build_cva_interpretation_markdown,
    build_cva_profile_table,
)

__all__ = [
    "CVAComparison",
    "CVAResult",
    "FlatCreditCurveConfig",
    "build_cva_comparison_table",
    "build_cva_interpretation_markdown",
    "build_cva_profile_table",
    "compute_cva_comparison",
    "compute_discount_factors",
    "compute_incremental_default_probabilities",
    "compute_unilateral_cva",
]

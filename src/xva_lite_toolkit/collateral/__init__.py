"""Simplified collateral and margin mechanics."""

from xva_lite_toolkit.collateral.margin import (
    apply_variation_margin,
    compute_collateralized_exposure_analytics,
)
from xva_lite_toolkit.collateral.models import (
    CollateralAgreementConfig,
    CollateralComparison,
)
from xva_lite_toolkit.collateral.plotting import save_collateral_impact_plot
from xva_lite_toolkit.collateral.reporting import (
    build_collateral_profile_table,
    build_collateral_summary_table,
)

__all__ = [
    "CollateralAgreementConfig",
    "CollateralComparison",
    "apply_variation_margin",
    "build_collateral_profile_table",
    "build_collateral_summary_table",
    "compute_collateralized_exposure_analytics",
    "save_collateral_impact_plot",
]

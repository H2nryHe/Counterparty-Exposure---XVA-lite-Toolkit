"""Typed containers for netting-set comparison outputs."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from xva_lite_toolkit.exposure.models import ExposureAnalytics

FloatArray = NDArray[np.float64]


@dataclass(frozen=True)
class NettingSetComparison:
    """Comparison between standalone trade exposures and a netted portfolio exposure."""

    time_grid: FloatArray
    trade_mtm: dict[str, FloatArray]
    standalone_analytics: dict[str, ExposureAnalytics]
    netted_analytics: ExposureAnalytics

    def validate(self) -> None:
        if not self.trade_mtm:
            raise ValueError("trade_mtm must contain at least one trade")
        expected_shape = next(iter(self.trade_mtm.values())).shape
        if self.time_grid.shape != (expected_shape[1],):
            raise ValueError("time_grid length must match the number of time points")
        for trade_id, mtm in self.trade_mtm.items():
            if mtm.shape != expected_shape:
                raise ValueError(
                    f"trade {trade_id} has shape {mtm.shape}, expected {expected_shape}"
                )
        if set(self.trade_mtm) != set(self.standalone_analytics):
            raise ValueError("standalone_analytics keys must match trade_mtm keys")

    @property
    def standalone_exposure_sum(self) -> FloatArray:
        return np.sum(
            [analytics.exposure for analytics in self.standalone_analytics.values()],
            axis=0,
        )

    @property
    def standalone_ee_sum(self) -> FloatArray:
        return np.sum(
            [analytics.ee for analytics in self.standalone_analytics.values()],
            axis=0,
        )

    @property
    def ee_benefit(self) -> FloatArray:
        return self.standalone_ee_sum - self.netted_analytics.ee

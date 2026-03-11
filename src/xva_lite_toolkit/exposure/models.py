"""Typed containers for future exposure analytics."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


@dataclass(frozen=True)
class ExposureAnalytics:
    """Exposure outputs derived from a future MtM matrix.

    Definitions:
    - future exposure at time ``t`` on path ``i`` is ``max(MtM[i, t], 0)``
    - EE is the pathwise average of exposure at each future date
    - EPE is the average EE across the horizon; if a time grid is supplied,
      the average is time-weighted using trapezoidal integration
    - PFE at confidence level ``q`` is the ``q`` quantile of exposure across paths
      at each future date
    """

    time_grid: FloatArray
    mtm: FloatArray
    exposure: FloatArray
    ee: FloatArray
    pfe: dict[float, FloatArray]
    epe: float

    def validate(self) -> None:
        if self.mtm.ndim != 2:
            raise ValueError("mtm must be a 2D array with shape (n_paths, n_times)")
        if self.exposure.shape != self.mtm.shape:
            raise ValueError("exposure must have the same shape as mtm")
        if self.ee.shape != (self.mtm.shape[1],):
            raise ValueError("ee must have shape (n_times,)")
        if self.time_grid.shape != (self.mtm.shape[1],):
            raise ValueError("time_grid must have shape (n_times,)")
        for confidence_level, values in self.pfe.items():
            if values.shape != (self.mtm.shape[1],):
                raise ValueError(
                    f"pfe values for confidence level {confidence_level} must have shape (n_times,)"
                )

"""Experimental D4-clip restart output guard (never a promoted release)."""
from dataclasses import dataclass
import math
from typing import Optional, Sequence

from lebre056.model import Forecast
from lebre056.model056d import Lebre056D

@dataclass
class RestartConfidence:
    """24 observed exact zeros, then a positive; protected until two positives or 24 ticks."""
    zero_run: int = 0
    remaining: int = 0
    positives: int = 0

    def observe(self, y: Optional[float], quarantine: bool = False) -> None:
        valid = not quarantine and y is not None and math.isfinite(y)
        positive = valid and y > 0.0
        if self.zero_run >= 24 and positive:
            self.remaining = 24
            self.positives = 1
        elif self.remaining:
            self.remaining -= 1
            self.positives = self.positives + 1 if positive else 0
            if self.positives >= 2 or self.remaining == 0:
                self.remaining = self.positives = 0
        self.zero_run = min(24, self.zero_run + 1) if valid and y == 0.0 else 0

class LebreRestartConfidence(Lebre056D):
    """Only the emitted forecast is protected; evidence and M1/M2 learn as in D4-clip."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, variant="D4", **kwargs)
        self._m1.clip = True
        self.restart_confidence = RestartConfidence()
        self.shadow_used = False

    def predict(self, x: Sequence[float]) -> Forecast:
        base = super().predict(x)
        self.shadow_used = not self.core_only and self.restart_confidence.remaining > 0
        if not self.shadow_used or self._L == self._L_core:
            return base
        if self._R_def:
            s = self._prod.s()
            w = (1.0-s)*self._H.weights()[1] + s*self._W.weights()[1]
            y = float((1.0-w)*self._R + w*self._L_core)
        else:
            y = float(self._L_core)
        # Correct interval center and coverage score for the prediction actually emitted.
        # _L, _h, _w and the state used by all point learners stay untouched.
        self._out = y
        q = self._qhat
        return Forecast(y, y-q if q is not None else math.nan,
                        y+q if q is not None else math.nan, base.t)

    def observe(self, y: Optional[float], quarantine: bool = False) -> None:
        super().observe(y, quarantine)
        if not self.core_only:
            self.restart_confidence.observe(y, quarantine)

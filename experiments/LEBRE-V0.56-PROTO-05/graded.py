"""D4-clip, with experimental output-only restart confidence."""
from dataclasses import dataclass, field
import math
from typing import Optional, Sequence

from lebre056.model import Forecast
from lebre056.model056d import Lebre056D
from prototype import RestartConfidence

POLICIES = ("binary", "half", "graded")

@dataclass
class RestartWeight:
    gate: RestartConfidence = field(default_factory=RestartConfidence)
    last_positive: bool = False

    def observe(self, y: Optional[float], quarantine: bool = False) -> None:
        self.gate.observe(y, quarantine)
        if not quarantine and y is not None and math.isfinite(y):
            self.last_positive = y > 0.0

    def weight(self, policy: str) -> float:
        if not self.gate.remaining:
            return 1.0
        if policy == "binary":
            return 0.0
        if policy == "half" or self.last_positive:
            return 0.5
        if policy == "graded":
            return 0.25
        raise ValueError(policy)

def core_without_m1(m) -> float:
    """Project the original M2 mixture with only M1's contribution suppressed."""
    if not m._R_def:
        return float(m._L_core)
    s = m._prod.s()
    w = (1-s)*m._H.weights()[1] + s*m._W.weights()[1]
    return float((1-w)*m._R + w*m._L_core)

def weighted_output(base: float, core: float, weight: float) -> float:
    if weight == 0.0:
        return core
    if weight == 1.0 or base == core:
        return base
    return float(base + (1.0-weight)*(core-base))

class LebreGradedConfidence(Lebre056D):
    """The control affects issued point/interval only; point-learning states are unchanged."""
    def __init__(self, *args, policy: str = "graded", **kwargs):
        if policy not in POLICIES:
            raise ValueError(policy)
        super().__init__(*args, variant="D4", **kwargs)
        self._m1.clip = True
        self.policy = policy
        self.restart_weight = RestartWeight()
        self.output_weight = 1.0

    def predict(self, x: Sequence[float]) -> Forecast:
        base = super().predict(x)
        self.output_weight = 1.0 if self.core_only else self.restart_weight.weight(self.policy)
        if self.output_weight == 1.0 or self._L == self._L_core:
            return base
        point = weighted_output(base.value, core_without_m1(self), self.output_weight)
        self._out = point
        q = self._qhat
        return Forecast(point, point-q if q is not None else math.nan,
                        point+q if q is not None else math.nan, base.t)

    def observe(self, y: Optional[float], quarantine: bool = False) -> None:
        super().observe(y, quarantine)
        if not self.core_only:
            self.restart_weight.observe(y, quarantine)

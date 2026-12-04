"""Candidata exploratória D4-G. Reusa a D4 congelada; não é v0.56 promovida."""
import math
from collections import deque

import numpy as np

from lebre056._core import CLIP_K, N_MIN
from lebre056._precision import DELTA_RLS
from lebre056._aggregation import AdaHedge
from lebre056.dormancy import DormantPrecisionExpert
from lebre056.model056d import Lebre056D
from lebre056.precision056d import PrecisionOnDemand

# Hipóteses de desenho, não parâmetros estimados em reserva.
TARGET_LAG_LIMIT = 16.0
RELATIVE_FLOOR = 0.01
REBASE_COUNT = 3
ABS_SCALE_FLOOR = 1e-12


class PrecisionGuard(PrecisionOnDemand):
    """D4 com proteção na saída e coordenadas do alvo limitadas durante a transição."""

    def __init__(self, d):
        super().__init__(d)
        self.clip = True
        self.scale_breaches = deque(maxlen=REBASE_COUNT)
        self.rebases = 0

    def _reset_surprise(self):
        self.se2 = None
        self.q = 1.0
        self.gap = 0

    def _select(self):
        previous = self.sel
        super()._select()
        if self.sel is not previous:
            # Usa apenas resumos dos alvos que já foram observados.
            relative = RELATIVE_FLOOR * math.sqrt(max(self.my2, 0.0))
            self.sdy = max(self.sdy, relative, ABS_SCALE_FLOOR)
            self.scale_breaches.clear()
            self._reset_surprise()
            self.fp += 4  # estimativa local: max, sqrt, multiplicação e max

    def predict(self, x, L):
        # A lógica de entrada/custo de PrecisionParam é preservada; a transformação do
        # alvo é diferente. O instante corrente ainda não tem um alvo observado.
        x = self._fill(x)
        self._x = x
        self.buf.append(x)
        if self.sel is None:
            self.z = self.e = None
            return L
        self.bufz.append((x[self.sel] - self.mu) / self.sd)
        H = np.asfortranarray(list(reversed(self.bufz)))
        bands = [H[a:b + 1].mean(0) if len(H) > a else np.zeros(len(self.sel)) for a, b in self.bands]
        ys = list(self.yobs)[::-1] + [self.muy] * (self.K - len(self.yobs))
        # Limitar antes da divisão evita overflow se a escala for muito pequena.
        cap = TARGET_LAG_LIMIT * self.sdy
        lags = np.clip(np.array(ys[:self.K]) - self.muy, -cap, cap) / self.sdy
        self.z = np.concatenate([[1.0], lags, np.ravel(np.array(bands).T)])
        k = len(self.z)
        self.fp += 2 * k + (2 + sum(b - a + 1 for a, b in self.bands)) * len(self.sel) + 4
        self.fp += 1 + 2 * self.K  # multiplicação para o limite e duas comparações por lag
        if self.n_rls < k or self.e2_core is None:
            self.e = None
            return L
        raw = float(self.w @ self.z)
        if not math.isfinite(raw):
            # Não entrega a previsão bruta nem atualiza o RLS com esse vetor.
            self.z = self.e = None
            return L
        B = CLIP_K * max(math.sqrt(self.e2_core), self._floor)
        self.e = min(max(raw, L - B), L + B)
        self.fp += 4
        if self.ag.n < N_MIN:
            return L
        w = self.ag.weights()
        return float(w[0] * L + w[1] * self.e)

    def _observe_scale(self, y, learn):
        if not learn or self.sel is None:
            self.scale_breaches.clear()
            return
        delta = abs(float(y) - self.muy)
        self.fp += 4  # subtração, valor absoluto, multiplicação e comparação
        if not math.isfinite(delta) or delta <= TARGET_LAG_LIMIT * self.sdy:
            self.scale_breaches.clear()
            return
        self.scale_breaches.append(delta)
        if len(self.scale_breaches) < REBASE_COUNT:
            return
        self.sdy = max(self.sdy, min(self.scale_breaches))
        self.fp += REBASE_COUNT  # mínimo de três desvios e máximo com escala antiga
        # Coordenadas mudaram: descarta parâmetros/exposição de risco anteriores.
        self.w.fill(0.0)
        self.P = np.eye(len(self.w)) * DELTA_RLS
        self.n_rls = 0
        self.ag = AdaHedge(2)
        self._reset_surprise()
        self.scale_breaches.clear()
        self.rebases += 1


class DormantPrecisionGuard(DormantPrecisionExpert, PrecisionGuard):
    def __init__(self, d):
        PrecisionGuard.__init__(self, d)
        self.dormant = False
        self.trial = False
        self.trials = self.low = 0
        self.sleeps = self.wakes = self.dormant_steps = 0
        self._sampled = False
        self._last_sample = -1
        self.ema_g = self.ema_s = None
        self.n_samples = 0

    def observe(self, y, L_core, learn, floor):
        super().observe(y, L_core, learn, floor)
        old = self.rebases
        self._observe_scale(y, learn)
        if self.rebases != old:
            # Reinicia a evidência do M1, não a evidência estrutural do núcleo.
            self.low = self.n_samples = 0
            self.ema_g = self.ema_s = None


class Lebre056Guarded(Lebre056D):
    """Mesma interface predict/observe/step; D4-G é somente experimental."""

    def __init__(self, n_inputs, season=None, season2=None, standardize=True, reference=None, core_only=False):
        super().__init__(n_inputs, season=season, season2=season2, standardize=standardize,
                         reference=reference, core_only=core_only, variant="A")
        self.variant056 = "D4-G"
        if not self.core_only:
            self._m1 = DormantPrecisionGuard(self.n_inputs)

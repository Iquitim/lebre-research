"""Offline, causal synthetic diagnostic; see PROTOCOL.md."""
import argparse
import json
import platform
import time
import warnings
from pathlib import Path

import lebre
import numpy as np

N, EVENT, WARMUP, SEASON = 960, 480, 240, 24
SEEDS = range(2026120600, 2026120632)
SCENARIOS = ("stationary", "seasonal", "lag_switch", "sign_switch",
             "outlier", "noise_burst", "random_walk")
WINDOWS = {"stable": (240, 480), "onset": (480, 481), "early": (481, 504),
           "later": (504, 600), "late_stable": (600, 960)}


def generate(scenario, seed):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(N, 2))
    eps = rng.normal(scale=0.35, size=N)
    if scenario == "random_walk":
        x = x.cumsum(axis=0)
    if scenario == "outlier":
        eps[EVENT] += 6
    if scenario == "noise_burst":
        eps[EVENT:EVENT + SEASON] *= 4
    y = np.zeros(N)
    for t in range(9, N):
        lag = 8 if scenario == "lag_switch" and t >= EVENT else 2
        coef = -0.85 if scenario == "sign_switch" and t >= EVENT else 0.85
        signal = coef * x[t - lag, 0] if scenario != "random_walk" else 0.
        cycle = 1.5 * np.sin(2 * np.pi * t / SEASON) if scenario == "seasonal" else 0.
        y[t] = 0.45 * y[t - 1] + signal + cycle + eps[t]
    return x, y


class RLS:
    """Intercept, y lags 1/2, optional y lag 24, x lags 1..8; forgetting=.99."""
    def __init__(self, seasonal):
        self.y = []
        self.x = []
        self.lags = (1, 2, SEASON) if seasonal else (1, 2)
        d = 1 + len(self.lags) + 16
        self.p = np.eye(d) * 10
        self.w = np.zeros(d)

    def predict(self, row):
        self.x.append(row)
        features = [1.] + [self.y[-i] if len(self.y) >= i else 0.
                           for i in self.lags]
        for lag in range(8):
            features.extend(self.x[-lag-1] if len(self.x) > lag else (0., 0.))
        self.z = np.asarray(features)
        self.pred = float(self.z @ self.w)
        return self.pred

    def observe(self, target):
        self.y.append(target)
        pz = self.p @ self.z
        denom = 0.99 + self.z @ pz
        self.w += pz * (target - self.pred) / denom
        self.p = (self.p - np.outer(pz, pz) / denom) / 0.99


class Persistence:
    def __init__(self, lag):
        self.lag = lag
        self.y = []

    def predict(self, _row):
        return self.y[-self.lag] if len(self.y) >= self.lag else (self.y[-1] if self.y else 0.)

    def observe(self, y):
        self.y.append(y)


def replay(model, x, y):
    pred = np.empty(len(y))
    start = time.perf_counter_ns()
    for t, target in enumerate(y):
        row = x[t-1] if t else (0., 0.)
        f = model.predict(row)
        pred[t] = f.value if hasattr(f, "value") else f
        model.observe(target)
    elapsed = (time.perf_counter_ns() - start) / len(y) / 1000
    if not np.isfinite(pred).all():
        raise FloatingPointError("nonfinite forecast")
    return pred, elapsed


def scores(err, scale):
    mae = {key: float(err[a:b].mean()) for key, (a,b) in WINDOWS.items()}
    rolling = np.convolve(err[EVENT:600], np.ones(SEASON) / SEASON, "valid")
    recovered = np.flatnonzero(rolling <= 1.25 * max(mae["stable"], scale * 1e-3))
    return {"mae": mae, "scaled_mae": {k:v/scale for k,v in mae.items()},
            "recovery": int(recovered[0] + SEASON - 1) if recovered.size else None,
            "post_event_abs_error": err[EVENT:600].tolist()}


def run():
    if (lebre.__version__, lebre.ALGORITHM_VERSION) != ("0.4.2", "LEBRE v0.55"):
        raise RuntimeError("Wrong baseline release")
    rows = []
    for scenario in SCENARIOS:
        seasonal = scenario == "seasonal"
        for seed in SEEDS:
            x, y = generate(scenario, seed)
            scale = max(float(np.std(y[WARMUP:EVENT])), 1e-8)
            models = {"lebre": lebre.Lebre(n_inputs=2, season=SEASON if seasonal else None),
                      "rls": RLS(seasonal), "last": Persistence(1),
                      "seasonal24": Persistence(SEASON)}
            for name, model in models.items():
                pred, us = replay(model, x, y)
                structure = []
                if name == "lebre":
                    structure = [{"t":e.t, "change":e.change, "added":e.added,
                                  "removed":e.removed} for e in model.events
                                 if e.outcome == "accepted" and e.change != "gate"]
                rows.append(dict(scenario=scenario, seed=seed, model=name,
                                 pre_event_sd=scale, us_per_step=us, structure=structure,
                                 **scores(abs(pred-y), scale)))
    return {"python":platform.python_version(), "numpy":np.__version__, "rows":rows}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    with warnings.catch_warnings():
        warnings.simplefilter("error", RuntimeWarning)
        data = run()
    args.output.write_text(json.dumps(data, allow_nan=False, separators=(",",":")) + "\n")


if __name__ == "__main__":
    main()

"""Single-parameter exploratory replay, not a library change."""
from contextlib import contextmanager
import math

import lebre
import lebre._precision as precision
import numpy as np

from benchmark import EVENT, SEASON, SEEDS, SCENARIOS, generate, replay

HORIZONS = {"stable":(240,480),"early":(480,504),"later":(504,600),"late":(600,960)}
CANDIDATE = .99 ** precision.EVERY


@contextmanager
def precision_forgetting(value):
    old = precision.LAMBDA_RLS
    precision.LAMBDA_RLS = value
    try:
        yield
    finally:
        precision.LAMBDA_RLS = old


def main():
    assert lebre.__version__ == "0.4.2"
    assert precision.EVERY == 8 and precision.LAMBDA_RLS == .999
    print("# Exploratory triage: M1 forgetting")
    print(f"\nCandidate lambda={CANDIDATE:.12f} per update; {math.log(.5)/math.log(.99):.1f} observations of nominal half-life.")
    print("Same synthetic seeds already used for diagnosis. Only M1 forgetting changed.")
    print("Cells are median / p95 of paired candidate-to-unchanged MAE ratios.")
    print("\n| Scenario | Stable | +0–23 | +24–119 | +120–479 |")
    print("|---|---:|---:|---:|---:|")
    tests = {}
    for scenario in SCENARIOS:
        ratios = {key:[] for key in HORIZONS}
        for seed in SEEDS:
            x,y = generate(scenario,seed)
            def run(value):
                with precision_forgetting(value):
                    model=lebre.Lebre(n_inputs=2,season=SEASON if scenario=="seasonal" else None)
                    f,_ = replay(model,x,y)
                return abs(f-y)
            a,b = run(.999), run(CANDIDATE)
            for k,(lo,hi) in HORIZONS.items():
                ratios[k].append(float(b[lo:hi].mean()/max(a[lo:hi].mean(),1e-8)))
        tests[scenario] = {k:np.quantile(v,[.5,.95]) for k,v in ratios.items()}
        print("| " + " | ".join([scenario,*[f"{m:.3f} / {q:.3f}" for m,q in tests[scenario].values()]])+" |",flush=True)
    target = ("lag_switch","sign_switch")
    stability = [(s,k) for s in SCENARIOS for k in HORIZONS if k=="stable" or s not in target]
    gates = {
        "both true changes, +24–119 median ≤0.90": all(tests[s]["later"][0]<=.90 for s in target),
        "stability and nuisance medians ≤1.05": all(tests[s][k][0]<=1.05 for s,k in stability),
        "all scenario-window p95 ≤1.25": all(q<=1.25 for by_window in tests.values() for _,q in by_window.values()),
    }
    print("\n## Decision")
    for g,ok in gates.items():
        print(f"- {'PASS' if ok else 'FAIL'}: {g}.")
    print("\n" + ("Advance to separate preregistration, not a release." if all(gates.values())
                   else "Do not advance this setting to independent validation."))
    assert precision.LAMBDA_RLS == .999


if __name__ == "__main__":
    main()

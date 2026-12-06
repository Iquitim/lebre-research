"""Render a paired baseline summary from benchmark.py JSON."""
import json
import sys
from pathlib import Path

import numpy as np
from benchmark import SCENARIOS, SEEDS, WINDOWS, EVENT


def main(path):
    data = json.loads(Path(path).read_text())
    idx = {(r["scenario"], r["seed"], r["model"]):r for r in data["rows"]}
    assert len(idx) == len(data["rows"]) == len(SCENARIOS)*len(SEEDS)*4
    print("# Synthetic baseline results")
    print(f"\nPython {data['python']}, NumPy {data['numpy']}, LEBRE 0.4.2 (v0.55).")
    print("Paired synthetic diagnostics only; no candidate or independent evidence.")
    print("\nEach scenario has 32 paired seeds. For each window, cells give")
    print("median / p90 / p95 of LEBRE-to-comparator MAE ratios (lower is better).")
    print("Ratios use a floor of 1e-8 for the comparator MAE.")
    print("\n| Scenario | Comparator | Stable | Onset | +1–23 | +24–119 | +120–479 |")
    print("|---|---|---:|---:|---:|---:|---:|")
    for s in SCENARIOS:
        a = [idx[s,seed,"lebre"] for seed in SEEDS]
        for model in ("rls","last","seasonal24"):
            b = [idx[s,seed,model] for seed in SEEDS]
            cells = []
            for w in WINDOWS:
                ar = np.array([r["mae"][w] for r in a])
                br = np.array([r["mae"][w] for r in b])
                cells.append("/".join(f"{x:.2f}" for x in np.quantile(ar / np.maximum(br,1e-8), [.5,.9,.95])))
            print("| " + " | ".join([s,model,*cells]) + " |")
    print("\n## Recovery after true breaks")
    print("\nNot recovered by +119 is right-censored. Median step shown only when")
    print("at least half of the sample recovered; censored runs sort after +119.")
    print("\n| Scenario | Model | Recovered by +119 | Median step |")
    print("|---|---|---:|---:|")
    for s in ("lag_switch","sign_switch"):
        for m in ("lebre","rls","last","seasonal24"):
            a = [idx[s,seed,m]["recovery"] for seed in SEEDS]
            b = sorted(120 if x is None else x for x in a)
            med = str(b[(len(b)-1)//2]) if b[(len(b)-1)//2] < 120 else "not reached"
            print(f"| {s} | {m} | {sum(x is not None for x in a)}/32 | {med} |")
    print("\n## Audit and runtime")
    print("\nAccepted non-gate structure events in +0–119 are diagnostic, not by")
    print("themselves false positives; stationary signals may be detected late.")
    print("\n| Scenario | Runs with acceptance in +0–119 | Runs adding an input at any step |")
    print("|---|---:|---:|")
    for s in SCENARIOS:
        a = [idx[s,seed,"lebre"]["structure"] for seed in SEEDS]
        ev = sum(any(EVENT <= e["t"] < EVENT+120 for e in run) for run in a)
        add = sum(any((e["added"] or "").startswith("x") for e in run) for run in a)
        print(f"| {s} | {ev}/32 | {add}/32 |")
    print("\nMedian end-to-end wall time per step, one environment (includes Python loop; not an embedded benchmark):")
    for m in ("lebre","rls","last","seasonal24"):
        us = np.median([r["us_per_step"] for r in data["rows"] if r["model"] == m])
        print(f"- {m}: {us:.1f} µs")
    print("\n## Worst paired event-window cases versus RLS")
    print("\nCombined event windows +0–119 use absolute MAE, with each row representing a single seed.")
    for s in SCENARIOS:
        pairs = []
        for seed in SEEDS:
            a,b = (float(np.mean(idx[s,seed,m]["post_event_abs_error"])) for m in ("lebre","rls"))
            pairs.append((a/max(b,1e-8),seed,a,b))
        ratio,seed,a,b = max(pairs)
        print(f"- {s}, seed {seed}: {ratio:.2f}× (MAE {a:.3f} vs {b:.3f}).")


if __name__ == "__main__":
    main(sys.argv[1])

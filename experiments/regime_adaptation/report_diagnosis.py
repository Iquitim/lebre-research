"""Render diagnostic statistics, including a common recovery threshold."""
import json
import sys
from pathlib import Path

import numpy as np

from diagnose import SCENARIOS, PERIODS, SEEDS

MODELS = ("full", "core", "m1mix", "rls")


def main(path):
    rows = json.loads(Path(path).read_text())
    assert len(rows) == len({(r["scenario"],r["seed"]) for r in rows}) == len(SCENARIOS)*len(SEEDS)
    print("# Structural change diagnostic")
    print("\nFrozen synthetic seeds; exploratory, not independent validation.")
    print("Full, structural core, core+M1 output before M2, and RLS-ARX.")
    print("Core trace exactly equals a separate core-only replay on every step.")
    print("\n| Scenario | Steps | Full MAE | Core MAE | Core+M1 MAE | RLS MAE | Mean M1 weight¹ | Mean M2 reference weight¹ | x0 active¹ |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for s in SCENARIOS:
        group = [r for r in rows if r["scenario"]==s]
        for i,(a,b) in enumerate(PERIODS):
            w = [r["windows"][i] for r in group]
            v = [np.median([r["mae"][m] for r in w]) for m in MODELS]
            v += [np.median([r[k] for r in w]) for k in ("m1","m2_ref")]
            v += [np.median([r["x0_active_steps"]/(b-a) for r in w])]
            print("| "+ " | ".join([s,f"{a}–{b-1}",*[f"{x:.3f}" for x in v]])+" |")
    print("\n¹ Across seeds, median of each seed's window average.")
    print("\n| True break | x0 active at 480 | x0 active at 599's next forecast | Common recovery Full/Core/Core+M1/RLS |")
    print("|---|---:|---:|---|")
    for s in ("lag_switch","sign_switch"):
        g = [r for r in rows if r["scenario"]==s]
        active = [sum("x0" in r["snapshots"][str(t)]["accepted"] for r in g) for t in (480,600)]
        recovered = [sum(r["common_recovery"][m] is not None for r in g) for m in MODELS]
        print(f"| {s} | {active[0]}/32 | {active[1]}/32 | "+"/".join(map(str,recovered))+" of 32 |")
    print("\nCommon recovery means the first 24-step rolling MAE below or equal to 1.25× the seed's pre-event RLS MAE by +119. Not sustained recovery.")
    print("\n## Event audit")
    for s in SCENARIOS:
        g = [r for r in rows if r["scenario"]==s]
        for name, pred in (
            ("x0 tested (outcome logged)",lambda e:e["change"]!="gate" and "x0" in (e["added"] or "")),
            ("x0 accepted",lambda e:e["outcome"]=="accepted" and "x0" in (e["added"] or "")),
            ("any structural acceptance",lambda e:e["outcome"]=="accepted" and e["change"]!="gate"),
        ):
            n = sum(any(480<=e["t"]<600 and pred(e) for e in r["structural_events"]) for r in g)
            print(f"- {s}, {name}, event timestamp 480–599: {n}/32.")
    print("\n## Layers and structure in extreme paired cases")
    for s in ("lag_switch","sign_switch"):
        g = [r for r in rows if r["scenario"]==s]
        key = lambda r:np.mean(abs(np.array(r["signed_error"]["full"]))) / np.mean(abs(np.array(r["signed_error"]["rls"])))
        for label,r in zip(("median-ranked","worst"),(sorted(g,key=key)[15],max(g,key=key))):
            print(f"- {s}, {label} seed {r['seed']}, full/RLS event MAE {key(r):.3f}:")
            for t in (480,504,600):
                d = r["snapshots"][str(t)]
                print(f"  - t={t}, active {d['accepted']}, x0 response {d['response']}, M1 {d['m1']:.3f}, M2 ref {d['m2_ref']:.3f}")


if __name__ == "__main__":
    main(sys.argv[1])

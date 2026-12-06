"""Summarize the fixed output; leave bulky raw per-seed JSON reproducible."""
import json
import sys
from pathlib import Path

import numpy as np

from run import CASES,WINDOWS

def main(file):
    d=json.loads(Path(file).read_text())
    print("# Shared-expert arbitration: diagnostic results")
    print(f"\nPython 3.12.16 / NumPy {d['numpy']} / lebre 0.4.2.")
    print("Native audit disabled: package forecasts, intervals and shadow values exactly identical in the invariant replay.")
    print(f"\nDevelopment selected: `{json.dumps(d['dev_choice']['ema'])}` and `{json.dumps(d['dev_choice']['cusum'])}`.")
    print("\n| Policy | Median event ratio | Stable median | Stable p95 | Stable/nuisance switches per 1000 | Event with switch |")
    print("|---|---:|---:|---:|---:|---:|")
    for k,s in d["summary"].items():
        rate="—" if s["rate"] is None else f"{s['rate']:.3f}"
        count="—" if s["event_switches"] is None else f"{s['event_switches']}/{s['event_trials']}"
        print(f"| {k} | {s['event_median']:.4f} | {s['stable_median']:.4f} | {s['stable_p95']:.4f} | {rate} | {count} |")
    print("\nAll ratios are paired against production forecasts; lower is better.\n")
    rows=d["rows"]
    print("| Case | Policy | Stable | Onset | +1–23 | +24–119 | +120–239 |")
    print("|---|---|---:|---:|---:|---:|---:|")
    for s in CASES:
        g=[r for r in rows if r["case"]==s]
        for k in ("audit","ema","cusum"):
            vals=[]
            for win in WINDOWS:
                if win=="event":
                    continue
                v=np.array([r["mae"][k][win]/max(r["mae"]["package"][win],1e-12) for r in g])
                vals.append("/".join(f"{x:.3f}" for x in np.quantile(v,[.5,.95])))
            print("| "+" | ".join([s,k,*vals])+" |")
    print("\nCells above are median / p95. One-step tail ratios can be unstable if reference errors are nearly zero.")
    print("\n## Measured holdout")
    p=d["physical"]
    if p:
        print(f"\nSZVAV SHA-256: `{p['file_sha256']}`. MAE in °F. Identical common rows.")
        print("\n| Group | Scored / grid rows | Package | E-audit | EMA | CUSUM | REF | Adaptive |")
        print("|---|---:|---:|---:|---:|---:|---:|---:|")
        for k,s in p["groups"].items():
            vals=[s["mae"][v] for v in ("package","audit","ema","cusum","ref","adaptive")]
            print(f"| {k} | {s['n']}/{s['grid_n']} |"+"|".join(f" {v:.4f} " for v in vals)+"|")
        for k in ("normal","fault","onset_clock_first_two_hours"):
            print(f"- {k} hard switch counts: {p['groups'][k]['switches']}.")
    else:
        print("Not run.")
    print("\nThis is a per-step paired comparison. One physical device is not an independent fleet. Do not interpret the day boundary as measured fault onset.")
    print("The selectors each keep one scalar accumulator and one mode bit; traces and output arrays are evaluation artifacts. Equal wall time, energy and MCU memory were not verified.")
if __name__=="__main__":
    main(sys.argv[1])

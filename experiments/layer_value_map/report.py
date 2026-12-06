"""Render common-row accuracy, layer deltas, and exposed operation counts."""
import json
from pathlib import Path
import sys

KEYS=("time_core","input_core","m1","full")


def format_edge(d):
    r=d.get("ratio")
    if r is None:
        return "—"
    lo,hi=d["ci95"]; p=d["paired_p95"]
    flag={"small_or_uncertain":"", "helps":" ✓", "hurts":" !"}[d["classification"]]
    return f"{100*(r-1):+.2f}%{flag} [{lo:.3f}–{hi:.3f}]; p95 {p:.3f}"


def table(groups):
    print("\n| Stream / window | n | Blocks | Ref → time core | + valid inputs | + M1 | + M2 |")
    print("|---|---:|---:|---|---|---|---|")
    for k,v in groups:
        cells=[format_edge(v["edges"][j]) for j in KEYS]
        print("| "+" | ".join([k,str(v["n"]),str(v["blocks"]),*cells])+" |")


def main(path):
    r=json.loads(Path(path).read_text())
    real=[(k,d["score"],d["fp"]) for k,d in r["measured"].items()]
    if "score" in r["ons"]:
        real.append(("ONS Itutinga",r["ons"]["score"],r["ons"]["fp"]))
    print("# What earns its place in LEBRE v0.55?")
    print("\nEach column compares a layer to the immediately previous forecast."
          " Negative is lower MAE. Brackets are paired 95% ratio intervals;"
          " p95 refers to paired block/seed ratios, not point-wise errors."
          " ✓ clear contribution and ! clear harm use the preregistered 2% threshold.")
    print("\n## Reused measured streams")
    table([(k,d) for k,d,_ in real])
    print("\n| Stream | Persistence MAE | Time only | Core + covariates | Core + M1 | Full M2 |")
    print("|---|---:|---:|---:|---:|---:|")
    for k,d,_ in real:
        print("| "+" | ".join([k,*[f"{x:.5f}" for x in d["mae"].values()]])+" |")
    print("\nAHU errors in °F; ONS errors in m³/s. Days/blocks are dependent within devices.")
    if "unavailable" in r["ons"]:
        print(f"\nONS not scored: {r['ons']['unavailable']}.")
    print("\n## Fresh synthetic seeds, known generator families")
    groups=[(f"{k}: {w}",x["windows"][w]) for k,x in r["synthetic"].items()
            for w in ("all","stable","transition","late")]
    table(groups)
    print("\nFor stationary and outlier controls, transition is a clock-aligned window.")
    print("\n## Analytic operations per step")
    print("\n| Stream | Core without covariates | Core with covariates | Full |")
    print("|---|---:|---:|---:|")
    for k,fp in [(k,f) for k,_,f in real]+[(k,d["fp"]) for k,d in r["synthetic"].items()]:
        print("| "+" | ".join([k,*[f"{fp[j]:.1f}" for j in ("core_without_inputs","core_with_inputs","full")]])+" |")
    print("\nPackage operation-count model only, not wall time or measured energy."
          " Reading a shadow M1 output does not disable the final layer and does"
          " not measure independent M1-only execution cost.")


if __name__=="__main__":
    main(sys.argv[1])

"""Render the frozen paired ablation."""
import json
from pathlib import Path
import sys

def pct(m):
    return "—" if m["ratio"] is None else f"{100*(m['ratio']-1):+.3f}%"

def main(path):
    d=json.loads(Path(path).read_text())
    print("# Paired M2 point-output ablation")
    print("\nFull M2 output versus pre-M2 adaptive, same learner and targets."
          " Changes in MAE are relative to adaptive alone; negative favors full M2.")
    print("\n| Equipment | Scored | Adaptive °F MAE | M2 °F MAE | Change | Paired ratio CI | ≥2% & CI <1 |")
    print("|---|---:|---:|---:|---:|---|---|")
    for k,block in d["measured"].items():
        m=block["metrics"]["all"]
        ci=" / ".join(f"{x:.4f}" for x in m.get("ci95",[])) or "—"
        print(f"| {k} | {m['n']} | {m['mae']['adaptive']:.5f} | {m['mae']['package']:.5f} |"
              f" {pct(m)} | {ci} | {'yes' if m['passes'] else 'no'} |")
    print("\n| Equipment | High disagreement n | Change | M2 changes adaptive n | Active-only change | Day p95 ratio |")
    print("|---|---:|---:|---:|---:|---:|")
    for k,x in d["measured"].items():
        v=x["metrics"]; b,c=v["disagree"],v["active"]; q=v["all"]["unit_quantiles"]["0.95"]
        print(f"| {k} | {b['n']} | {pct(b)} | {c['n']} | {pct(c)} | {q:.4f} |")
    print("\nHigh disagreement is an expert forecast gap ≥0.5 °F before observing the target.")
    print("Day bootstrap treats days as blocks, not independent devices. Active-only is descriptive.")
    print("\n| Synthetic scenario | Scored | Stable Δ | +0–119 Δ | +0–119 median seed ratio | +0–119 p95 | High disagreement Δ |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for k,s in d["synthetic"].items():
        v=s["metrics"]; q=v["post_or_aligned"]["unit_quantiles"]
        print(f"| {k} | {v['all']['n']} | {pct(v['stable'])} | {pct(v['post_or_aligned'])} |"
              f" {q['0.5']:.4f} | {q['0.95']:.4f} | {pct(v['disagree'])} |")
    print("\n24 fresh seeds per scenario. Non-change cases use an aligned +0–119 window; outlier is not a regime change.")
    print("Synthetic ratios pool common absolute errors; seed quantiles are separately paired.")
    print("No claim of energy savings, identical intervals or general field performance.")

if __name__=="__main__":
    main(sys.argv[1])

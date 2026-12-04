"""Exploratory predeclared aggregates, no holdout inference."""
from collections import defaultdict
import json, math, sys
from pathlib import Path
from statistics import median
import numpy as np
P=Path(__file__).resolve().parent
V=("v0.55","D4-clip","fixed8","PROTO-04")
def rd(f):return [json.loads(l) for l in (P/f).read_text().splitlines()]
def geo(r):return math.exp(sum(map(math.log,r))/len(r))
def build():
    synth=rd("sintetico.jsonl");real=rd("desenvolvimento.jsonl")
    assert len(synth)==240 and len(real)==50
    assert len({(r["case"],r["seed"],r["scale"]) for r in synth})==240
    assert len({(r["family"],r["ident"]) for r in real})==50
    SS={}
    for k in dict.fromkeys(x["case"] for x in synth):
        a=[x["metrics"] for x in synth if x["case"]==k]
        SS[k]={}
        for v in V:
            m=[x[v] for x in a]
            r=[x["recovery"] for x in m if x["recovery"] is not None]
            SS[k][v]=dict(n=len(m),mae24_median=median(x["mae24"] for x in m),
                peak_worst=max(x["peak"] for x in m),peak_median=median(x["peak"] for x in m),
                recovery_median=median(r) if r else None,recovery_censored=len(m)-len(r),
                protected24_median=median(x["protected24"] for x in m),
                mae_late_median=median(x["mae_late"] for x in m))
    FF={}
    for k in dict.fromkeys(x["family"] for x in real):
        a=[x["metrics"] for x in real if x["family"]==k]
        FF[k]={}
        for v in V:
            ev=[e for x in a for e in x[v]["events"]]
            FF[k][v]=dict(n=len(a),mse_to_v055=geo([x[v]["mse"]/x["v0.55"]["mse"] for x in a]),
                mse_to_d4clip=geo([x[v]["mse"]/x["D4-clip"]["mse"] for x in a]),
                cost_base_median=median(x[v]["cost_base"] for x in a),protected=sum(x[v]["protected"] for x in a),
                series_protected=sum(x[v]["protected"]>0 for x in a),n_events=len(ev),
                peak_ratio_max=max((e["peak_ratio"] for e in ev),default=None),exceeds=sum(e["peak_ratio"]>1.50 for e in ev))
    cm=defaultdict(list)
    for x in real:
        a=x["metrics"];aa=a["D4-clip"]["events"];bb=a["PROTO-04"]["events"]
        assert [(v["t"],v["kind"]) for v in aa]==[(v["t"],v["kind"]) for v in bb]
        for o,n in zip(aa,bb):cm[o["kind"]].append((o,n))
    by={}
    for k,v in cm.items():
        z=[n["peak"]-o["peak"] for o,n in v]
        has=[n["mae6"]-o["mae6"] for o,n in v if n["mae6"] is not None and o["mae6"] is not None]
        by[k]=dict(n=len(v),peak_improved=sum(i<-1e-9 for i in z),peak_worsened=sum(i>1e-9 for i in z),
                   mae6_diff_median=median(has) if has else None,mae6_worse=sum(a>1e-9 for a in has))
    S=SS["sustained"]; R=[FF[x]["PROTO-04"] for x in ("camels_cl","bdg2")]
    tri=dict(finite=True,sustained_mae_guard=S["PROTO-04"]["mae24_median"]<=1.05*S["D4-clip"]["mae24_median"],
             real_mse_guard=all(k["mse_to_d4clip"]<=1.02 for k in R) and R[0]["mse_to_v055"]<1,
             real_tail_guard=R[1]["exceeds"]==0)
    return dict(synthetic=SS,real=FF,building_event_pairs=by,triage=tri,passed=all(tri.values()))
if __name__=="__main__":print(json.dumps(build(),indent=2,ensure_ascii=False,allow_nan=False))

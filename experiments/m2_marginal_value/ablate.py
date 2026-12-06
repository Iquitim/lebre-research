"""Pair M2 point forecasts with pre-M2 adaptive output on the same replay."""
import argparse
import csv
from datetime import datetime, timedelta
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np

DATASETS = {"SZCAV":"21403020","MZVAV-2-1":"21403011"}
Y = "AHU: Supply Air Temperature"
X1 = "AHU: Outdoor Air Temperature"
X2 = "AHU: Supply Air Fan Status"
WARMUP = 300
MIN_RUN = 720


def import_replay(path):
    spec = importlib.util.spec_from_file_location("frozen_gate_replay",path)
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def schema(f):
    with f.open(encoding="utf-8-sig") as s:
        raw=next(csv.reader(s))
    out={k.strip() for k in raw}
    if len(out)!=len(raw):
        raise ValueError("duplicate normalized column")
    return out


def load(f,inputs):
    with f.open(encoding="utf-8-sig") as s:
        reader=csv.DictReader(s)
        rename={t.strip():t for t in reader.fieldnames}
        num=lambda x: float(x) if x not in ("","NA","NaN") else np.nan
        rows=sorted((datetime.strptime(r[rename["Datetime"]],"%m/%d/%Y %H:%M"),
                     [num(r[rename[k]]) for k in (Y,*inputs)]) for r in reader)
    if len(rows)!=len({d for d,_ in rows}):
        raise ValueError("duplicate time stamp")
    return rows


def segments(rows):
    begin=0
    for k in range(1,len(rows)):
        if rows[k][0]-rows[k-1][0]!=timedelta(minutes=1):
            yield rows[begin:k]
            begin=k
    if rows:
        yield rows[begin:]


def errors(p,y):
    # Columns are fixed reference, adaptive, emitted, lower, upper.
    return abs(p[:,:3]-y[:,None])


def pack(p,y,mask):
    if not mask.any():
        return {"n":0,"error_sums":[0.,0.,0.]}
    return {"n":int(mask.sum()),"error_sums":errors(p[mask],y[mask]).sum(axis=0).tolist()}


def reduction(blocks,bootstrap=False):
    n = sum(a["n"] for a in blocks)
    e = np.asarray([a["error_sums"] for a in blocks])
    s = e.sum(axis=0) if len(e) else np.zeros(3)
    if not n:
        return {"n":0,"mae":None,"ratio":None,"sufficient":False}
    d=s[1]
    ret={"n":n,"mae":dict(zip(("reference","adaptive","package"),(s/n).tolist())),
         "ratio":float(s[2]/d) if d>0 else None,"sufficient":n>=100}
    ratios=e[e[:,1]>0,2]/e[e[:,1]>0,1]
    if len(ratios):
        ret["unit_quantiles"]={str(q):float(np.quantile(ratios,q)) for q in (.5,.9,.95,1.)}
    if bootstrap and n>=100 and len(ratios)>=2:
        e=e[np.array([a["n"] for a in blocks])>0]
        idx=np.random.default_rng(64130).integers(len(e),size=(2000,len(e)))
        denom=e[idx,1].sum(axis=1); nom=e[idx,2].sum(axis=1)
        r=nom[denom>0]/denom[denom>0]
        ret["ci95"]=np.quantile(r,[.025,.975]).tolist()
    return ret


def measured(m, files):
    ins=(X1,X2) if all(X2 in schema(f) for f in files.values()) else (X1,)
    out={}
    for name,f in files.items():
        rows=load(f,ins)
        runs=list(segments(rows))
        buckets={}
        model_ops=[]
        for run in runs:
            if len(run)<MIN_RUN:
                continue
            mat=np.asarray([r[1] for r in run]); y=mat[:,0]
            p,_=m.trace(mat[:,1:],y)
            dates=np.array([r[0].date().isoformat() for r in run])
            good=m.valid(p,y)&(np.arange(len(p))>=WARMUP)
            model_ops.append(dict(start=str(run[0][0]),end=str(run[-1][0]),n=len(run),
                                  scored=int(good.sum())))
            for day in np.unique(dates):
                dt=dates==day
                if not (dt&good).any():
                    continue
                assert day not in buckets,"more than one retained run in day"
                common=good&dt
                dis=abs(p[:,1]-p[:,0])>=.5
                active=abs(p[:,2]-p[:,1])>1e-9
                buckets[day]={"all":pack(p,y,common),
                              "disagree":pack(p,y,common&dis),
                              "active":pack(p,y,common&active)}
        ret={k:reduction([v[k] for v in buckets.values()],True) for k in ("all","disagree","active")}
        ret["all"]["passes"]=bool(ret["all"]["sufficient"] and ret["all"]["ratio"]<=.98
                                  and ret["all"].get("ci95",[0,1])[1]<1)
        out[name]=dict(sha256=hashlib.sha256(f.read_bytes()).hexdigest(),input_names=ins,
                   raw_rows=len(rows),runs=len(runs),retained_runs=model_ops,days=buckets,metrics=ret)
    return out


def synthetic(m):
    out={}
    t=np.arange(m.N)
    for s in m.CASES:
        r = {}
        for seed in range(2026123000,2026123024):
            x,y=m.synthetic(s,seed)
            p,_=m.trace(x,y)
            common=m.valid(p,y)&(t>=WARMUP)
            dis=abs(p[:,1]-p[:,0])>=.35
            a=abs(p[:,2]-p[:,1])>1e-9
            r[str(seed)]={"all":pack(p,y,common),"disagree":pack(p,y,common&dis),
                          "active":pack(p,y,common&a),"stable":pack(p,y,common&(t<m.EVENT)),
                          "post_or_aligned":pack(p,y,common&(t>=m.EVENT)&(t<m.EVENT+120)),
                          "post_disagree":pack(p,y,common&(t>=m.EVENT)&(t<m.EVENT+120)&dis)}
        out[s]=dict(seeds=r,metrics={k:reduction([d[k] for d in r.values()]) for k in next(iter(r.values()))})
    return out


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--replay",type=Path,default=Path("../shared_expert_arbitration/run.py"))
    ap.add_argument("--data",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args()
    m=import_replay(a.replay)
    report=dict(numpy=np.__version__,shared_replay_sha256=hashlib.sha256(a.replay.read_bytes()).hexdigest(),
                measured=measured(m,{k:a.data/v for k,v in DATASETS.items()}),
                synthetic=synthetic(m))
    a.output.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main()

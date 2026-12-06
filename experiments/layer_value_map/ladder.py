"""Matched causal forecast ladder. State and package remain unchanged."""
import argparse
import csv
from datetime import datetime
import hashlib
import importlib.util
import json
from pathlib import Path

import lebre
import numpy as np

NAMES=("persistence","time_core","input_core","m1","full")
W=300
IDS={"SZCAV":"21403020","MZVAV-2-1":"21403011","SZVAV":"21403023"}


def load_module(path,key):
    spec=importlib.util.spec_from_file_location(key,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def trace(x,y,check=False):
    assert (lebre.__version__,lebre.ALGORITHM_VERSION)==("0.4.2","LEBRE v0.55")
    full=lebre.Lebre(x.shape[1])
    time=lebre.Lebre(x.shape[1],core_only=True)
    shadow=lebre.Lebre(x.shape[1],core_only=True) if check else None
    pred=np.empty((len(y),len(NAMES)))
    z=np.zeros(x.shape[1])
    for i,target in enumerate(y):
        past=x[i-1] if i else z
        emitted=full.predict(past).value
        p0=time.predict(z).value
        pred[i]=full._R,p0,full._L_core,full._L,emitted
        obs=float(target) if np.isfinite(target) else None
        if shadow is not None:
            q=shadow.predict(past).value
            np.testing.assert_equal(q,full._L_core)
            shadow.observe(obs)
        full.observe(obs)
        time.observe(obs)
    cost={"full":float(full.cost_per_step),"core_without_inputs":float(time.cost_per_step),
          "core_with_inputs":float(full.core.cost_per_step)}
    if shadow is not None:
        np.testing.assert_equal(cost["core_with_inputs"],shadow.cost_per_step)
    return pred,cost


def record(pred,target,block,mask):
    good=mask&np.isfinite(target)&np.isfinite(pred).all(axis=1)
    err=abs(pred[good]-target[good,None])
    keys=block[good]
    return {str(k):{"n":int((keys==k).sum()),"err":err[keys==k].sum(axis=0).tolist()}
            for k in np.unique(keys)}


def rollup(records):
    keys=sorted(records)
    n=sum(records[k]["n"] for k in keys)
    z=np.asarray([records[k]["err"] for k in keys])
    if not n:
        return {"n":0,"blocks":0}
    total=z.sum(axis=0)
    res={"n":n,"blocks":len(z),"mae":dict(zip(NAMES,(total/n).tolist())),"edges":{}}
    idx=np.random.default_rng(91873).integers(len(z),size=(2000,len(z)))
    sums=z[idx].sum(axis=1)
    for i,k in enumerate(NAMES[1:],1):
        if total[i-1]==0:
            res["edges"][k]={"ratio":None}
            continue
        ratio=float(total[i]/total[i-1])
        use=sums[:,i-1]>0
        ci=np.quantile(sums[use,i]/sums[use,i-1],[.025,.975]).tolist()
        b=z[:,i-1]>0
        quant=np.quantile(z[b,i]/z[b,i-1],[.5,.95,1.]).tolist()
        tag=("helps" if ratio<=.98 and ci[1]<1 else
             "hurts" if ratio>=1.02 and ci[0]>1 else "small_or_uncertain")
        res["edges"][k]=dict(ratio=ratio,ci95=ci,paired_median=quant[0],
                             paired_p95=quant[1],paired_max=quant[2],classification=tag)
    return res


def add(blocks,key,n,err):
    if key in blocks:
        q=blocks[key]
        q["n"]+=n
        q["err"]=(np.array(q["err"])+err).tolist()
    else:
        blocks[key]={"n":n,"err":err}


def mean_cost(xs):
    if not xs:
        return {}
    return {k:float(np.average([d[k] for _,d in xs],weights=[n for n,_ in xs]))
            for k in xs[0][1]}


def load_hvac(file, columns):
    rows=[]
    flagged=0
    with file.open(encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        names={k.strip():k for k in reader.fieldnames}
        if len(names)!=len(reader.fieldnames):
            raise ValueError("duplicate column after trimming")
        for r in reader:
            t=datetime.strptime(r[names["Datetime"]],"%m/%d/%Y %H:%M")
            raw=[r[names[k]] for k in columns]
            flagged+=raw.count("#VALUE!")
            vals=[np.nan if v in ("","NA","NaN","#VALUE!") else float(v) for v in raw]
            rows.append((t,vals))
    rows.sort(key=lambda v:v[0])
    if len({t for t,_ in rows})!=len(rows):
        raise ValueError("duplicate timestamp")
    return rows,flagged


def hvac(m,d):
    result={}
    for k,f in IDS.items():
        rows,flagged=load_hvac(d/f,(m.Y,m.X1,m.X2))
        blocks={}; costs=[]; starts=[]
        for run in m.segments(rows):
            if len(run)<720:
                continue
            mat=np.asarray([r[1] for r in run])
            y=mat[:,0]
            p,c=trace(mat[:,1:],y,check=not costs)
            cost=(len(y),c); costs.append(cost)
            days=np.array([r[0].date().isoformat() for r in run])
            for day,b in record(p,y,days,np.arange(len(run))>=W).items():
                add(blocks,day,b["n"],b["err"])
            starts.append([str(run[0][0]),str(run[-1][0]),len(run)])
        result[k]={"score":rollup(blocks),"daily":blocks,"fp":mean_cost(costs),"runs":starts,
                   "source_sha256":hashlib.sha256((d/f).read_bytes()).hexdigest(),
                   "source_spreadsheet_errors_as_missing":flagged}
    return result


def simulated(m):
    windows={"stable":(300,600),"transition":(600,720),"late":(720,1200),"all":(300,1200)}
    t=np.arange(m.N)
    result={}
    for case in m.CASES:
        b={k:{} for k in windows}; costs=[]
        for seed in range(2026124000,2026124024):
            x,y=m.synthetic(case,seed)
            p,c=trace(x,y,check=not costs)
            costs.append((len(y),c))
            for k,(lo,hi) in windows.items():
                b[k].update(record(p,y,np.full(len(y),seed),(t>=lo)&(t<hi)))
        result[case]={"windows":{k:rollup(v) for k,v in b.items()},"fp":mean_cost(costs)}
    return result


def ons(a):
    if a.ons_data is None or a.ons_snapshot is None:
        return {"unavailable":"data directory and frozen SHA manifest required"}
    try:
        m=load_module(a.ons_script,"pinned_ons_parser")
        x,y,hashes,audit=m.load(a.ons_data)
        snapshot=json.loads(a.ons_snapshot.read_text())
        if hashes!=snapshot["sources"]:
            return {"unavailable":"raw snapshot differs from archived file hashes"}
    except (FileNotFoundError,ModuleNotFoundError) as exc:
        return {"unavailable":type(exc).__name__}
    p,c=trace(x[:,None],y,True)
    t=np.arange(len(y))
    mark=int(np.searchsorted(m.GRID,m.CUT_TEST))
    b=record(p,y,(t-mark)//168,t>=mark)
    return {"score":rollup(b),"weekly":b,"fp":c,"source_audit":audit,
            "test_grid_hours":int((t>=mark).sum())}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--replay",type=Path,default=Path("../shared_expert_arbitration/run.py"))
    p.add_argument("--m2-script",type=Path,default=Path("../m2_marginal_value/ablate.py"))
    p.add_argument("--ons-script",type=Path,default=Path("../ons_cascade_lag/run.py"))
    p.add_argument("--ons-snapshot",type=Path,default=Path("../ons_cascade_lag/result.json"))
    p.add_argument("--ons-data",type=Path)
    p.add_argument("--hvac-data",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    result=dict(numpy=np.__version__,
                measured=hvac(load_module(a.m2_script,"pinned_hvac_parser"),a.hvac_data),
                ons=ons(a),synthetic=simulated(load_module(a.replay,"pinned_generator")))
    a.output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main()

"""Repeatable shadow comparison. No modified LEBRE package is distributed."""
import argparse
import csv
from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path

import lebre
import numpy as np

N, EVENT, WARMUP = 1200, 600, 300
DEV = range(2026121000,2026121012)
TEST = range(2026122000,2026122032)
TRUE = ("sign","loss","arrival")
NUISANCE = ("stable_arx","stable_walk","outlier")
CASES = (*TRUE,*NUISANCE)
WINDOWS = {"stable":(300,600),"onset":(600,601),"early":(601,624),
           "later":(624,720),"event":(600,720),"tail":(720,840)}
TARGS = ("AHU: Supply Air Temperature",
         "AHU: Outdoor Air Temperature","AHU: Supply Air Fan Status",
         "AHU: Heating Coil Valve Control Signal","AHU: Cooling Coil Valve Control Signal")


def synthetic(case,seed):
    rng=np.random.default_rng(seed)
    x=rng.normal(size=(N,2))
    eps=rng.normal(scale=.35,size=N)
    y=np.zeros(N)
    for i in range(8,N):
        after=i>=EVENT
        walk=case=="stable_walk" or (case=="loss" and after) or (case=="arrival" and not after)
        if walk:
            y[i]=y[i-1]+eps[i]
        else:
            sign=-1. if case=="sign" and after else 1.
            y[i]=.45*y[i-1]+.85*sign*x[i-2,0]+eps[i]
        if case=="outlier" and i==EVENT:
            y[i]+=6.
    return x,y


def trace(x,y,disable_gate=False):
    assert (lebre.__version__,lebre.ALGORITHM_VERSION)==("0.4.2","LEBRE v0.55")
    m=lebre.Lebre(n_inputs=x.shape[1])
    if disable_gate:
        m._review=lambda _t:None
    pred=np.full((len(y),5),np.nan)
    mode=np.zeros(len(y),dtype=bool)
    for i,v in enumerate(y):
        row=x[i-1] if i else np.zeros(x.shape[1])
        f=m.predict(row)
        mode[i]=m._mode=="LEBRE"
        pred[i]=m._R,m._L,f.value,f.lower,f.upper
        m.observe(float(v) if np.isfinite(v) else None)
    return pred,mode


def valid(pred,y):
    return np.isfinite(y)&np.isfinite(pred[:,:3]).all(axis=1)


def lossdiff(pred,y):
    a,b=abs(y-pred[:,0]),abs(y-pred[:,1])
    d=np.zeros(len(y))
    mask=valid(pred,y)
    d[mask]=(a[mask]-b[mask])/(a[mask]+b[mask]+1e-12)
    return d,mask


def select(d,valid_,kind,param):
    out=np.zeros(len(d),dtype=bool)
    mode=False
    s=0.
    a,b=param
    for i,v in enumerate(d):
        out[i]=mode
        if not valid_[i] or kind=="never":
            continue
        if kind=="ema":
            s+=a*(v-s)
            if s>b:
                mode=True
            elif s<-b:
                mode=False
        else:
            s=max(0.,s+(-v if mode else v)-a)
            if s>b:
                mode=not mode
                s=0.
    return out


def mae(pred,y,m):
    if not m.any():
        raise ValueError("no valid observations")
    return float(abs(pred[m]-y[m]).mean())


def windows(n):
    t=np.arange(n)
    return {k:(t>=a)&(t<b) for k,(a,b) in WINDOWS.items()}


def switches(mode):
    return np.r_[False,mode[1:]!=mode[:-1]]


def prepare(case,seed):
    x,y=synthetic(case,seed)
    p,m=trace(x,y)
    d,b=lossdiff(p,y)
    assert b[WARMUP:].all()
    w=windows(len(y))
    return case,seed,y,p,m,d,b,w


def calibration(rows,kind):
    if kind=="ema":
        candidates=[(kind,(a,b)) for a in (.04,.12,.25) for b in (.02,.08,.18,.35)]
    else:
        candidates=[(kind,(a,b)) for a in (.02,.08,.18) for b in (1.,3.,6.,12.)]
    candidates.append(("never",(0.,0.)))
    all_rows=[]
    for i,(name,param) in enumerate(candidates):
        ratios=[]
        count=den=0
        for s,_,y,p,_,d,b,w in rows:
            m=select(d,b,name,param)
            srt=np.where(m,p[:,1],p[:,0])
            stable=w["stable"] if s in TRUE else np.arange(len(y))>=WARMUP
            count+=int((switches(m)&b&stable).sum())
            den+=int((b&stable).sum())
            if s in TRUE:
                win=w["event"]&b
                ratios.append(mae(srt,y,win)/max(mae(p[:,0],y,win),1e-12))
        all_rows.append(dict(name=name,param=param,ratio=float(np.median(ratios)),
                             stable_switches=count,stable_n=den,order=i,
                             switch_rate=1000*count/den))
    pool=[r for r in all_rows if r["switch_rate"]<=1.]
    return min(pool,key=lambda r:(r["ratio"],r["stable_switches"],r["order"])),all_rows


def policies(p,y,m,chosen):
    d,b=lossdiff(p,y)
    modes={"audit":m,**{key:select(d,b,v["name"],v["param"]) for key,v in chosen.items()}}
    f={"ref":p[:,0],"adaptive":p[:,1],"package":p[:,2],
       **{key:np.where(s,p[:,1],p[:,0]) for key,s in modes.items()}}
    return f,modes,b


def score(row,chosen):
    s,seed,y,p,m,_,_,w=row
    f,modes,b=policies(p,y,m,chosen)
    stable=w["stable"] if s in TRUE else np.arange(len(y))>=WARMUP
    rates={k:int((switches(v)&stable&b).sum()) for k,v in modes.items()}
    first={}
    for k,v in modes.items():
        hits=np.flatnonzero(switches(v)&w["event"]&b)
        first[k]=int(hits[0]-EVENT) if len(hits) else None
    return dict(case=s,seed=seed,stable_n=int((stable&b).sum()),stable_switches=rates,
                first_switch=first,mae={k:{n:mae(v,y,b&win) for n,win in w.items()} for k,v in f.items()})


def summarize(rows,key):
    def ratios(chosen,win):
        return [r["mae"][key][win]/max(r["mae"]["package"][win],1e-12) for r in chosen]
    change=[r for r in rows if r["case"] in TRUE]
    ev=ratios(change,"event")
    stable=ratios(rows,"stable")
    med=float(np.median(stable))
    p95=float(np.quantile(stable,.95))
    c=sum(r["stable_switches"].get(key,0) for r in rows)
    n=sum(r["stable_n"] for r in rows)
    rate=1000*c/n if key in rows[0]["stable_switches"] else None
    return dict(event_median=float(np.median(ev)),stable_median=med,stable_p95=p95,
        rate=rate,stable_switches=c if rate is not None else None,stable_n=n,
        event_switches=sum(r["first_switch"].get(key) is not None for r in change) if rate is not None else None,
        event_trials=len(change),passes=bool(rate is not None and rate<=1 and
                                np.median(ev)<=.95 and med<=1.02 and p95<=1.10))


def physical(file,chosen):
    lines=list(csv.DictReader(file.open()))
    rows=[]
    for r in lines:
        date=datetime.strptime(r["Datetime"],"%m/%d/%Y %H:%M")
        if datetime(2017,9,18)<=date<datetime(2017,9,25):
            number=lambda s: float(s) if s not in ("","NA") else np.nan
            rows.append((date,r["Fault Detection Ground Truth"],[number(r[x]) for x in TARGS]))
    rows.sort(key=lambda r:r[0])
    assert str(rows[0][0])=="2017-09-18 00:00:00" and str(rows[-1][0])=="2017-09-24 23:58:00"
    assert all(b[0]-a[0]==timedelta(minutes=1) for a,b in zip(rows,rows[1:]))
    label=np.array([r[1]=="1" for r in rows])
    expected=np.array([r[0].day in (18,19,22) for r in rows])
    np.testing.assert_array_equal(label,expected)
    matrix=np.asarray([r[2] for r in rows])
    x,y=matrix[:,1:],matrix[:,0]
    p,m=trace(x,y)
    f,modes,b=policies(p,y,m,chosen)
    b[:WARMUP]=False
    days=np.array([str(r[0].date()) for r in rows])
    onset=np.array([r[0].day==22 and r[0].hour<2 for r in rows])
    groups={"fault":label,"normal":~label,"onset_clock_first_two_hours":onset,
            **{k:days==k for k in np.unique(days)}}
    out={}
    for name,g in groups.items():
        z=b&g
        out[name]=dict(n=int(z.sum()),grid_n=int(g.sum()),
                       mae={k:mae(v,y,z) for k,v in f.items()},
                       switches={k:int((switches(v)&z).sum()) for k,v in modes.items()})
    return dict(file_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),groups=out)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--physical",type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    x,y=synthetic("arrival",DEV.start)
    normal,m=trace(x,y)
    no_audit,_=trace(x,y,True)
    np.testing.assert_array_equal(normal,no_audit)
    dev=[prepare(s,k) for s in CASES for k in DEV]
    best,grid={},{}
    for policy in ("ema","cusum"):
        best[policy],grid[policy]=calibration(dev,policy)
    rows=[score(prepare(s,k),best) for s in CASES for k in TEST]
    report=dict(numpy=np.__version__,audit_disabled_exact=True,dev_choice=best,dev_grid=grid,
                rows=rows,summary={k:summarize(rows,k) for k in rows[0]["mae"]},
                physical=physical(a.physical,best) if a.physical else None)
    a.output.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main()

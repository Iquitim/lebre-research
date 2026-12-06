"""Exploratory Camargos → Itutinga test; frozen rules in PROTOCOL.md."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pyarrow.compute as pc
import pyarrow.parquet as pq

START = np.datetime64("2024-01-01T00","h")
CUT_VAL = np.datetime64("2025-01-01T00","h")
CUT_TEST = np.datetime64("2026-01-01T00","h")
END = np.datetime64("2026-12-01T00","h")
GRID = np.arange(START,END,dtype="datetime64[h]")
BANDS = ((1,1),(2,2),(3,4),(5,8),(9,16))
AR = (1,2,3,6,12,24,48,168)
UP, DOWN = "CAMARGOS","ITUTINGA"
FILES = [f"DADOS_HIDROLOGICOS_HO_{y}_{m:02d}.parquet"
         for y in (2024,2025,2026) for m in range(1,13) if (y,m)!=(2026,12)]
COLS = ("nom_reservatorio","din_instante","val_vazaoafluente","val_vazaodefluente")


def normalize(value):
    if value is None:
        return None
    number = float(value)
    return number if np.isfinite(number) and number>=0 else None


def collapse(measurements):
    good = {v for i in measurements if (v:=normalize(i)) is not None}
    return (next(iter(good)) if len(good)==1 else np.nan),len(good)>1


def hour_start(value):
    ts = np.datetime64(value,"s")
    h = ts.astype("datetime64[h]")
    if ts==h:
        return h-np.timedelta64(1,"h")
    if int(h.astype("int64"))%24==23 and ts==h+np.timedelta64(59,"m"):
        return h
    raise ValueError("unrecognized hour-end label")


def load(data):
    values = {UP:{},DOWN:{}}
    hashes = {}
    for name in FILES:
        f = data/name
        hashes[name] = hashlib.sha256(f.read_bytes()).hexdigest()
        tab = pq.read_table(f,columns=list(COLS))
        names=pc.ascii_upper(pc.ascii_trim_whitespace(tab[COLS[0]]))
        mask=pc.or_(pc.equal(names,UP),pc.equal(names,DOWN))
        positions = pc.indices_nonzero(mask)
        names=pc.take(names,positions).to_pylist()
        stamp, influent, effluent = (pc.take(tab[col],positions).to_pylist() for col in COLS[1:])
        for a,b,c,d in zip(names,stamp,influent,effluent):
            if b is None:
                continue
            key = hour_start(b)
            if START<=key<END:
                values[a].setdefault(key,[]).append(d if a==UP else c)
    diagnostics = {}
    grid = {}
    for name,v in values.items():
        m = {k:collapse(z) for k,z in v.items()}
        grid[name] = np.array([m.get(i,(np.nan,False))[0] for i in GRID])
        diagnostics[name]=dict(raw_rows=sum(map(len,v.values())),hours_with_rows=len(v),
                               valid_hours=int(np.isfinite(grid[name]).sum()),
                               duplicate_hours=sum(len(z)>1 for z in v.values()),
                               conflicting_hours=sum(conflict for _,conflict in m.values()))
    return grid[UP],grid[DOWN],hashes,diagnostics


def features(x,y):
    t = np.arange(184,len(y))
    own = np.column_stack([*(y[t-j] for j in AR),
          *(f(2*np.pi*t/p) for p in (24,168) for f in (np.sin,np.cos))])
    def bands(shift):
        xx = np.column_stack([x[t-shift-j] for j in range(1,17)])
        return xx,np.column_stack([xx[:,a-1:b].mean(axis=1) for a,b in BANDS])
    raw,group = bands(0)
    placebo_raw,placebo = bands(168)
    delayed_raw,delayed = bands(2)
    common = np.isfinite(np.column_stack([y[t],own,raw,placebo_raw,delayed_raw])).all(axis=1)
    return (t[common], y[t[common]], own[common], group[common], raw[common],
            placebo[common],delayed[common])


def fit_predict(a,y,train,eval_):
    b,z = a[train],y[train]
    if len(z)<200:
        raise ValueError("too few usable training rows")
    mu,sd=b.mean(axis=0),b.std(axis=0)
    sd=np.where(sd>1e-12,sd,1.)
    b=(b-mu)/sd
    mean=z.mean()
    w=np.linalg.solve(b.T@b+.001*len(b)*np.eye(b.shape[1]),b.T@(z-mean))
    return (a[eval_]-mu)/sd@w+mean


def summarize(new,base,t):
    if base.sum()<=0:
        raise ValueError("Zero reference error")
    w = (t-np.searchsorted(GRID,CUT_TEST))//168
    unique = np.unique(w)
    a=np.array([new[w==i].sum() for i in unique])
    b=np.array([base[w==i].sum() for i in unique])
    idx=np.random.default_rng(9142).integers(len(a),size=(2000,len(a)))
    ratio=a[idx].sum(axis=1)/b[idx].sum(axis=1)
    months=GRID[t].astype("datetime64[M]")
    return dict(ratio=float(new.sum()/base.sum()),
        ci95=[float(v) for v in np.quantile(ratio,[.025,.975])],
        calendar_blocks=len(a),improved_blocks=int((a<b).sum()),
        monthly={str(m):dict(n=int((months==m).sum()),
              candidate_mae=float(new[months==m].mean()),
              reference_mae=float(base[months==m].mean())) for m in np.unique(months)})


def passes(r,cov):
    return cov>=.90 and r["ratio"]<=.98 and r["ci95"][1]<1


def choose(own,group,raw,y,fit,val):
    best=float(abs(fit_predict(np.column_stack([own,group]),y,fit,val)-y[val]).mean())
    choice=None
    var=group.copy()
    for k,(a,b) in enumerate(BANDS):
        if a==b:
            continue
        for j in range(a,b+1):
            var[:,k]=raw[:,j-1]
            er=float(abs(fit_predict(np.column_stack([own,var]),y,fit,val)-y[val]).mean())
            if er<best:
                best,choice=er,(k,j)
        var[:,k]=group[:,k]
    return choice


def evaluate(x,y):
    t,z,own,group,raw,placebo,delayed=features(x,y)
    fit=GRID[t]<CUT_VAL
    val=(GRID[t]>=CUT_VAL)&(GRID[t]<CUT_TEST)
    test=GRID[t]>=CUT_TEST
    if min(fit.sum(),val.sum(),test.sum())<200:
        raise ValueError("insufficient data")
    total=int((GRID>=CUT_TEST).sum())
    cov=float(test.sum()/total)
    preds={"persistence":own[test,0],"ar":fit_predict(own,z,~test,test)}
    for name,f in (("grouped",group),("placebo",placebo),("delayed",delayed)):
        preds[name]=fit_predict(np.column_stack([own,f]),z,~test,test)
    err={k:abs(p-z[test]) for k,p in preds.items()}
    contrasts={k:summarize(err[k],err["ar"],t[test]) for k in ("grouped","placebo","delayed")}
    s1=passes(contrasts["grouped"],cov)
    out=dict(coverage=cov,n=int(test.sum()),total_hours=total,fit_rows=int(fit.sum()),
             selection_rows=int(val.sum()),mae={k:float(v.mean()) for k,v in err.items()},
             versus_ar=contrasts,stage1_pass=s1,stage2=None)
    if s1:
        choice=choose(own,group,raw,z,fit,val)
        chosen=group.copy()
        label=None
        if choice:
            k,j=choice
            chosen[:,k]=raw[:,j-1]
            label=dict(band=BANDS[k],exact_lag_hours=j)
        exact=abs(fit_predict(np.column_stack([own,chosen]),z,~test,test)-z[test])
        contrast=summarize(exact,err["grouped"],t[test])
        out["stage2"]=dict(selected=label,mae=float(exact.mean()),comparison=contrast,
                           passes=passes(contrast,cov))
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data",default=Path("data"),type=Path)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    x,y,hashes,data=load(args.data)
    out=dict(sources=hashes,source_audit=data,numpy=np.__version__,
             hour_start_first=str(START),hour_start_stop_exclusive=str(END),**evaluate(x,y))
    args.output.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main()

"""Execute the frozen VAL-03 protocol once, exporting only per-series summaries."""
import sys, json, zipfile, math, warnings
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from collections import deque
from itertools import repeat

import numpy as np
import pandas as pd

from cohort import HERE,E,CLDIR,CLFILES,MEDIA,load,digest,verify_sources

for sub in ("LEBRE-V0.52-PROTO-01","LEBRE-V0.55-COMP-01","LEBRE-V0.56-PROTO-02","LEBRE-V0.56-PROTO-03","LEBRE-V0.56-DIAG-04"):
    sys.path.insert(0,str(E/sub))
from data_v052 import _ffill_inputs, _spike_filter
from benchmark import fit
from comp_analise import reps

NAMES=("v0.55","D4-clip","RLS-ARX")
LAM=(.99,.999,.9999)
PAIRS=((1,0),(1,2),(0,2))

def read_data(cohort,fam):
    ids=cohort[fam]
    if fam=="camels_cl":
        idx=pd.date_range("1990-01-01","2014-12-31",freq="D")
        parts=[]
        for f in CLFILES:
            with zipfile.ZipFile(CLDIR/f) as z:
                with z.open(z.namelist()[0]) as fd:
                    df=pd.read_csv(fd,sep="\t",index_col=0,encoding="latin-1",usecols=lambda c:c.strip().strip('"') in ids or c.strip().strip(chr(34))=="gauge_id" or c.startswith("Unnamed:"))
            df.index=pd.to_datetime(df.index.astype(str).str.strip().str.strip('"'))
            df.columns=[str(c).strip().strip('"') for c in df.columns]
            assert set(df.columns)==set(ids)
            parts.append(df.apply(pd.to_numeric,errors="coerce").reindex(idx))
        for ident in ids:
            y=parts[0][ident].to_numpy(float,copy=True); y[y<0]=np.nan
            X,q=_ffill_inputs(np.column_stack([p[ident].to_numpy(float) for p in parts[1:]]))
            yield ident,X,y,q,dict(reference="persistence")
    else:
        w=pd.read_csv(MEDIA/"weather.csv",parse_dates=["timestamp"])
        ms={}
        for kind in sorted({i.split(":")[0] for i in ids}):
            p=MEDIA/f"{kind}_cleaned.csv"
            idx=pd.read_csv(p,nrows=0).columns[0]
            want=[i.split(":")[1] for i in ids if i.startswith(kind+":")]
            ms[kind]=pd.read_csv(p,index_col=0,parse_dates=True,usecols=[idx]+want)
        for ident in ids:
            kind,bid=ident.split(":"); s=ms[kind][bid]
            w0=w[w.site_id==bid.split("_")[0]].drop_duplicates("timestamp",keep="first").set_index("timestamp").reindex(s.index)
            y=s.to_numpy(float,copy=True); y[y<0]=np.nan; y=_spike_filter(y,168)
            X,q=_ffill_inputs(w0[["airTemperature","dewTemperature"]].to_numpy(float))
            yield ident,X,y,q,dict(reference="seasonal",season=24,season2=168)

def feature_x(X,nb):
    d=X.shape[1]; mean=np.zeros(d); accum=np.zeros(d); stdx=np.zeros_like(X)
    for t,x in enumerate(X):
        if t>=2: stdx[t]=np.clip((x-mean)/np.sqrt(np.maximum(accum/(t-1),1e-24)),-8,8)
        dx=x-mean; mean+=dx/(t+1); accum+=dx*(x-mean)
    return np.column_stack([np.pad(stdx,((k,0),(0,0)))[:len(X)] for k in range(nb)])

def arx(xlags,y,q,ly,lam):
    n=1+xlags.shape[1]+len(ly); assert n==11
    p0=np.eye(n)*100.; P=p0.copy(); w=np.zeros(n)
    last=0.; past=np.zeros(max(ly)); f=np.empty(len(y))
    phi=np.ones(n)
    for t in range(len(y)):
        phi[1:1+xlags.shape[1]]=xlags[t]
        phi[-len(ly):]=past[ly-1]
        f[t]=w@phi
        if np.isfinite(y[t]):
            last=float(y[t])
            if not q[t]:
                Pf=P@phi; den=lam+phi@Pf
                if not np.isfinite(den) or den<=0:
                    P=p0.copy()
                else:
                    g=Pf/den; w+=g*(last-f[t])
                    new=(P-np.outer(g,Pf))/lam; P=(new+new.T)*.5
                    if not np.isfinite(P).all() or np.min(P.diagonal())<=0: P=p0.copy()
        past[1:]=past[:-1]; past[0]=last
    # Analytic proxy, excludes memory moves and branch predicates; fixed prediction/standardization + update operations.
    cost=2*n+9*(xlags.shape[1]//(3 if max(ly)>4 else 2))+(6*n*n+8*n-2*n)*np.mean(np.isfinite(y)&~q)
    return f,float(cost)

def restart(y,q,cut,err,rms):
    good=np.isfinite(y)
    zeros=0; events=[]
    for t,v in enumerate(y):
        if zeros>=24 and good[t] and not q[t] and v>0 and t>=cut and t+24<=len(y):
            mask=good[t:t+24]
            if mask.sum()>=12:
                peaks=[float(e[t:t+24][mask].max()) for e in err[:2]]
                events.append({"step":t,"baseline_peak":peaks[0],"candidate_peak":peaks[1],
                               "ratio":peaks[1]/max(peaks[0],rms,1e-12)})
        zeros=zeros+1 if good[t] and not q[t] and v==0 else 0
    return events

def job(args):
    fam,fi,j,(ident,X,y,q,kw)=args
    n=len(y); cut=n//5; calib=np.arange(n//10,cut); mask=np.isfinite(y); ok=mask.copy(); ok[:cut]=False
    assert np.isfinite(X).all() and ok.sum()>0 and mask[:cut].any()
    f=[]; core_ref=None; cost=[]
    warn=0
    for name in NAMES[:2]:
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter("always",RuntimeWarning)
            pred,core,ev,st,meta=fit(X,y,q,name,kw,start=cut)
        warn+=sum(issubclass(w.category,RuntimeWarning) for w in ws)
        if core_ref is None: core_ref=(core,ev,st)
        else: assert core_ref==(core,ev,st)
        f.append(pred); cost.append(meta["cost"])
    ly=np.array([1,2,3,4] if fi==0 else [1,2,24,168])
    xf=feature_x(X,2 if fi==0 else 3)
    def loss(lam):
        pred,_=arx(xf[:cut],y[:cut],q[:cut],ly,lam)
        kk=calib[mask[calib]]
        z=np.mean((y[kk]-pred[kk])**2)
        return z if np.isfinite(z) else float("inf")
    lam=min(LAM,key=loss)
    pred,c=arx(xf,y,q,ly,lam);f.append(pred); cost.append(c)
    err=np.abs(np.asarray(f)-y)
    finite=bool(np.isfinite(np.asarray(f)[:,cut:]).all())
    if not finite:
        raise FloatingPointError((fam,ident,"nonfinite forecasts"))
    mse=(err[:,ok]**2).mean(axis=1)
    if not np.isfinite(mse).all() or not (mse>0).all():
        raise FloatingPointError((fam,ident,"zero/nonfinite MSE"))
    se=err[:,ok]**2; ratios=[]; boots=[]
    for a,b in PAIRS:
        ratio,v=reps(se[a],se[b],30 if fi==0 else 168,np.random.default_rng([2026120403,fi,j]))
        # Apply the same 1e-12 log floor as in the protocol (no result excluded).
        w=np.maximum(v,np.log(1e-12))
        assert np.isfinite(w).all()
        ratios.append(ratio); boots.append(w)
    rms=float(np.sqrt(np.mean(err[0,:cut][mask[:cut]]**2)))
    ev=restart(y,q,cut,err,rms) if fi else []
    rec=dict(family=fam,id=ident,n_scored=int(ok.sum()),mse=dict(zip(NAMES,mse)),ratios=ratios,cost=dict(zip(NAMES,cost)),
             peak=dict(zip(NAMES,err[:,ok].max(axis=1))),rls_lambda=lam,finite=finite,
             restart_event_count=len(ev),warmup_baseline_rmse=rms,worst_restart=max(ev,key=lambda x:x["ratio"],default=None),
             numeric_warnings=warn)
    return rec,np.array(boots)

def ci(z):
    return [float(np.exp(v)) for v in np.quantile(z,[.025,.975])]
def aggregate(all_rec,all_rep):
    by={}
    labels=["D4-clip/v0.55","D4-clip/RLS-ARX","v0.55/RLS-ARX"]
    for fi,fam in enumerate(("camels_cl","bdg2")):
        sub=[x for x in all_rec if x["family"]==fam]; comp=np.log(np.maximum(1e-12,[x["ratios"] for x in sub]))
        v=np.stack([r for x,r in zip(all_rec,all_rep) if x["family"]==fam]).mean(0)
        groups={}
        for j,x in enumerate(sub):
            k=x["id"] if fi==0 else x["id"].split(":")[1].split("_")[0]
            groups.setdefault(k,[]).append(j)
        gs=list(groups.values()); sums=np.array([comp[g].sum(0) for g in gs]); nn=np.array(list(map(len,gs)))
        picks=np.random.default_rng([2026120404,fi]).integers(0,len(gs),(10000,len(gs)))
        rb=sums[picks].sum(1)/nn[picks].sum(1)[:,None]
        by[fam]={label:dict(geo=float(np.exp(comp[:,j].mean())),ic95=ci(v[j]),sensitivity_ic95=ci(rb[:,j])) for j,label in enumerate(labels)}
        by[fam]["n"]=len(sub)
    bdg=[x for x in all_rec if x["family"]=="bdg2"]
    e=[r for r in bdg if r["worst_restart"] is not None]
    sites=len({r["id"].split(":")[1].split("_")[0] for r in e})
    worst=max(bdg,key=lambda x:x["ratios"][0])
    tail=max(e,key=lambda x:x["worst_restart"]["ratio"],default=None)
    med_cost=float(np.median([r["cost"]["D4-clip"]/r["cost"]["v0.55"] for r in all_rec]))
    criteria={
        "V1_basin":by["camels_cl"][labels[0]]["ic95"][1]<1., "V2_building":by["bdg2"][labels[0]]["ic95"][1]<=1.02,
        "finite":all(r["finite"] for r in all_rec),"cost":med_cost<=1.25,"worst_meter":worst["ratios"][0]<=1.25,
        "restart_coverage":len(e)>=10 and sites>=3, "restart_peak":tail is not None and tail["worst_restart"]["ratio"]<=1.5
    }
    return dict(families=by,median_cost_clip_to_baseline=med_cost, criteria=criteria, passes=all(criteria.values()),
         worst_meter=dict(id=worst["id"],ratio=worst["ratios"][0]),
         restart=dict(meters=len(e),sites=sites,events=sum(x["restart_event_count"] for x in e),
            worst=dict(id=tail["id"],**tail["worst_restart"]) if tail else None),
         costs={f:{m:float(np.median([r["cost"][m] for r in all_rec if r["family"]==f])) for m in NAMES} for f in by})

def main():
    # No target reading or forecast without the preregistered cohort, code and hashes.
    for line in (HERE/"FREEZE.sha256").read_text().splitlines():
        h,f=line.split(); assert digest(HERE/f)==h,(f,"hash")
    verify_sources()
    cohort=load(HERE/"COHORT.json")["cohort"]
    assert {f:len(set(ids)) for f,ids in cohort.items()}=={"camels_cl":33,"bdg2":60}
    out=HERE/"results"; out.mkdir(exist_ok=False)
    row=[]; boot=[]
    with (out/"series.jsonl").open("w") as fo:
        for fi,fam in enumerate(("camels_cl","bdg2")):
            data=list(read_data(cohort,fam))
            assert [a[0] for a in data]==cohort[fam]
            tasks=[(fam,fi,i,t) for i,t in enumerate(data)]
            with ProcessPoolExecutor(8) as pool:
                for r,b in pool.map(job,tasks):
                    row.append(r); boot.append(b)
                    print(json.dumps(r,ensure_ascii=False,allow_nan=False),file=fo,flush=True)
                    print(fam,len(row),flush=True)
    ans=aggregate(row,boot)
    (out/"resultado.json").write_text(json.dumps(ans,indent=2,ensure_ascii=False,allow_nan=False)+"\n")
    print(json.dumps(ans,ensure_ascii=False,allow_nan=False))
if __name__=="__main__":
    main()

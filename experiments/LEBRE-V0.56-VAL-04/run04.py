"""One frozen normal stream per model plus local missing-data branches at verified restarts."""
import argparse, json, sys, math, zipfile
from copy import deepcopy
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd

from cohort04 import P,E,ROOT,BDG,GB,PERIOD,GB_COLS,gb_map,gb_data,digest,load
for sub in ("LEBRE-V0.56-PROTO-05","LEBRE-V0.56-PROTO-04","LEBRE-V0.56-PROTO-02","LEBRE-V0.52-PROTO-01",
            "LEBRE-V0.55-COMP-01"):
    sys.path.append(str(E/sub))
from graded import RestartWeight, core_without_m1, weighted_output
from lebre056.model056d import Lebre056D
from data_v052 import _ffill_inputs,_spike_filter
from comp_analise import reps

NAMES=("v0.55","D4-clip","graded")
FAMS=("camels_gb","bdg2")

def auc(y,q,cut):
    """Window selection uses evaluation outcomes, never model information."""
    z=0;nat=[];strong=[]
    for t,v in enumerate(y):
        ok=np.isfinite(v) and not q[t]
        if z>=24 and ok and v>0 and t>=cut and t+25<=len(y):
            yy=y[t:t+24]; qq=q[t:t+24]
            if np.isfinite(yy).sum()>=12:
                nat.append(t)
                e=(np.isfinite(y[t+1:t+25])&(y[t+1:t+25]>0)&~q[t+1:t+25])
                if e[:6].all() and e.sum()>=12:
                    strong.append(t)
        z=z+1 if ok and v==0 else 0
    return nat,strong

def make(d,kw):
    a=Lebre056D(d,variant="A",**kw)
    b=Lebre056D(d,variant="D4",**kw);b._m1.clip=True
    return a,b,RestartWeight()

def point(state,x):
    a,b,w=state
    v=a.predict(x).value; d=b.predict(x).value
    k=w.weight("graded")
    g=d if k==1.0 or b._L==b._L_core else weighted_output(d,core_without_m1(b),k)
    return v,d,g

def update(state,y,q):
    obs=float(y) if np.isfinite(y) else None
    a,b,w=state
    a.observe(obs,bool(q));b.observe(obs,bool(q));w.observe(obs,bool(q))

def branch(state,X,y,q,t):
    """After observing the initial positive, withhold later measurements causally."""
    S=deepcopy(state);fs=[]
    for k in range(1,25):
        j=t+k
        fs.append(point(S,X[t] if k<=4 else X[j]))
        update(S,np.nan if k in (2,3) else y[j],k<=4 or q[j])
    return np.asarray(fs).T

def bdg(ids):
    weather=pd.read_csv(BDG/"weather.csv",parse_dates=["timestamp"])
    vals={}
    for typ in sorted({x.split(":")[0] for x in ids}):
        p=BDG/f"{typ}_cleaned.csv"; idx=pd.read_csv(p,nrows=0).columns[0]
        names=[x.split(":")[1] for x in ids if x.startswith(typ+":")]
        d=pd.read_csv(p,index_col=0,parse_dates=True,usecols=[idx]+names)
        for name in names:
            t=d[name];site=name.split("_")[0]
            w=weather[weather.site_id==site].drop_duplicates("timestamp",keep="first").set_index("timestamp").reindex(t.index)
            y=t.to_numpy(float,copy=True);y[y<0]=np.nan;y=_spike_filter(y,168)
            X,q=_ffill_inputs(w[["airTemperature","dewTemperature"]].to_numpy(float))
            vals[f"{typ}:{name}"]=X,y,q
    for k in ids:
        yield k,*vals[k],dict(season=24,season2=168,reference="seasonal")

def basins(ids):
    with zipfile.ZipFile(GB) as z:
        by=gb_map(z)
        for k in ids:
            a=gb_data(z,by[k]); y=a[GB_COLS[0]].to_numpy(float)
            X,q=_ffill_inputs(a[list(GB_COLS[1:])].to_numpy(float))
            yield k,X,y,q,dict(reference="persistence")

def run_one(task):
    fam,fi,si,(ident,X,y,q,kw)=task
    cut=len(y)//5;mask=np.isfinite(y)
    ok=mask.copy();ok[:cut]=False
    nat,strong=auc(y,q,cut) if fi else ([],[])
    wanted=set(strong);stress={}
    st=make(X.shape[1],kw);f=np.empty((3,len(y)));active=0
    for j,(x,z,qq) in enumerate(zip(X,y,q)):
        f[:,j]=point(st,x)
        active+=int(j>=cut and st[2].weight("graded")!=1.)
        update(st,z,qq)
        if j in wanted: stress[j]=branch(st,X,y,q,j)
    finite=np.isfinite(f).all() and all(np.isfinite(v).all() for v in stress.values())
    if not finite:raise FloatingPointError((fam,ident,"forecast non-finite"))
    errors=np.abs(f-y); se=errors[:,ok]**2
    mse=se.mean(1)
    if not (np.isfinite(mse).all() and (mse>0).all()):raise FloatingPointError((fam,ident,"invalid main score"))
    reps_out=[]
    for comp in (0,1):
        p,v=reps(se[2],se[comp],168 if fi else 30,np.random.default_rng([2026120408,fi,si]))
        assert np.isfinite(v).all(),(fam,ident,comp,"undefined bootstrap")
        reps_out.append(v)
    rms=float(np.sqrt(np.mean(errors[0,:cut][mask[:cut]]**2)))
    nat_records=[]
    for t in nat:
        m=np.nanmax(errors[:,t:t+24],axis=1)
        den=max(float(m[0]),rms,1e-12)
        nat_records.append(dict(step=t,peaks=m.tolist(),ratio=float(m[2]/den),
             natural_gap=bool((~mask[t+1:t+24]|q[t+1:t+24]).any())))
    stress_records=[]
    for t in strong:
        z=stress[t];e=np.abs(z-y[t+1:t+25])
        assert np.isfinite(e[:,:6]).all()
        p=np.nanmax(e,axis=1)
        stress_records.append(dict(step=t,mae6=e[:,:6].mean(1).tolist(),peaks=p.tolist(),ratio=float(p[2]/max(float(p[0]),rms,1e-12))))
    A,B,W=st
    return dict(family=fam,id=ident,site=ident.split(":")[1].split("_")[0] if fi else ident,
                n=int(ok.sum()),mse=dict(zip(NAMES,mse.tolist())),active=active,finite=bool(finite),
                cost_base=dict(zip(NAMES,(A.cost_per_step,B.cost_per_step,B.cost_per_step))),
                normal_events=nat_records,missing_stress=stress_records),np.array(reps_out)

def ci(z):return [float(np.exp(v)) for v in np.quantile(z,[.025,.975])]

def aggregate(rows,boots):
    fam={}
    for name in FAMS:
        ix=[j for j,r in enumerate(rows) if r["family"]==name]
        x=np.array([[rows[j]["mse"][n] for n in NAMES] for j in ix])
        b=np.stack([boots[j] for j in ix]).mean(0)
        fam[name]=dict(n=len(ix),active=sum(rows[j]["active"] for j in ix),comparisons={
             NAMES[c]:dict(ratio=float(np.exp(np.log(x[:,2]/x[:,c]).mean())),ic95=ci(b[c])) for c in (0,1)})
    rr=[r for r in rows if r["family"]=="bdg2"]
    real=[(r["id"],r["site"],x) for r in rr for x in r["normal_events"]]
    stress=[(r["id"],r["site"],x) for r in rr for x in r["missing_stress"]]
    def report(events):
        ids={k for k,_,_ in events};sites={s for _,s,_ in events}
        worst=max(events,key=lambda a:a[2]["ratio"],default=None)
        return dict(meters=len(ids),sites=len(sites),events=len(events),
                    worst=dict(id=worst[0],**worst[2]) if worst else None,exceed=sum(a[2]["ratio"]>1.5 for a in events))
    nat=report(real);gap=report(stress)
    nat["with_natural_gap"]=sum(a[2]["natural_gap"] for a in real)
    by={}
    for _,site,x in stress:
        by.setdefault(site,np.zeros(3))[:] += x["mae6"]
    if by:
        a=np.vstack(list(by.values()))
        tot=a.sum(0)
        picks=np.random.default_rng(2026120409).integers(0,len(a),(10000,len(a)))
        sums=a[picks].sum(1)
        assert (tot>0).all() and (sums[:,1]>0).all()
        gap["mae6_ratio_D4"]=float(tot[2]/tot[1])
        gap["mae6_ratio_v055"]=float(tot[2]/tot[0])
        gap["mae6_D4_upper95"]=float(np.quantile(sums[:,2]/sums[:,1],.95))
    g=dict(finite=all(x["finite"] for x in rows),
           noninferiority=all(v["ic95"][1]<=1.02 for x in fam.values() for v in x["comparisons"].values()),
           natural_coverage=nat["meters"]>=10 and nat["sites"]>=3,natural_tail=nat["events"]>0 and nat["exceed"]==0,
           missing_coverage=gap["meters"]>=8 and gap["sites"]>=3 and gap["events"]>=20,
           missing_mae=gap.get("mae6_D4_upper95",1e100)<=1.05,
           missing_tail=gap["events"]>0 and gap["exceed"]==0)
    return dict(families=fam,normal_restart=nat,missing_stress=gap,criteria=g,passes=all(g.values()))

def verify():
    for l in (P/"FREEZE.sha256").read_text().splitlines():
        h,p=l.split();assert h==digest(P/p)
    cohort=load(P/"COHORT.json")
    assert len(set(cohort["bdg2"]))==60 and len(set(cohort["camels_gb"]))==30
    for f,h in cohort["sha256"].items():assert digest(BDG/f)==h,f
    return cohort
def main():
    ap=argparse.ArgumentParser();ap.add_argument("mode",choices=("verify","run"));args=ap.parse_args()
    C=verify()
    if args.mode=="verify":
        print("Frozen code, 90 cohorts and all source hashes verified.");return
    dest=P/"results";dest.mkdir(exist_ok=False)
    rows=[]; boots=[]
    with (dest/"series.jsonl").open("w") as out:
        for fi,fam in enumerate(FAMS):
            a=list((basins if fi==0 else bdg)(C[fam]))
            assert [v[0] for v in a]==C[fam]
            with ProcessPoolExecutor(8) as pool:
                for r,b in pool.map(run_one,[(fam,fi,j,z) for j,z in exhibit(a)]):
                    print(json.dumps(r,allow_nan=False),file=out,flush=True)
                    rows.append(r);boots.append(b);print(fam,len(rows),flush=True)
    ans=aggregate(rows,boots)
    (dest/"resultado.json").write_text(json.dumps(ans,indent=2,allow_nan=False)+"\n")
def exhibit(x):return enumerate(x)
if __name__=="__main__":main()

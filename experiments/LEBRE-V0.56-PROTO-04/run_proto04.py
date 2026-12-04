"""Frozen exploratory benchmark. The final reserve is not read."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib,json,sys
from pathlib import Path
import numpy as np
import pandas as pd

P=Path(__file__).resolve().parent
E=P.parent; ROOT=E.parent
for sub in ("LEBRE-V0.56-PROTO-02","LEBRE-V0.56-DATA-01","LEBRE-V0.52-PROTO-01","LEBRE-V0.56-VAL-03"):
    sys.path.append(str(E/sub))
import dados_v056 as D
from data_v052 import _spike_filter,_ffill_inputs
from lebre056.model056d import Lebre056D
from lebre056.precision056 import DormantPrecisionParam
from prototype import LebreRestartConfidence
from run import restart

models=("v0.55","D4-clip","fixed8","PROTO-04")
cases=("pulse","sustained","intermittent","missing","control")
scales=(.01,1000.)
T0=480
def make(case,seed,s):
    rng=np.random.default_rng(seed)
    k=np.arange(850); X=rng.normal(size=(len(k),3)); e=rng.normal(0,1.0,size=len(k))
    main=np.maximum(15,50+7*X[:,0]+2*np.sin(k/8)+e)
    y=main.copy()
    q=np.zeros(len(y),bool)
    if case!="control":
        y[400:T0]=0.; y[T0:]=main[T0:]+14.
        if case=="pulse": y[T0+1:T0+78]=0.
        elif case=="intermittent":
            y[T0:T0+72]=np.where(np.arange(72)%4==0,y[T0:T0+72],0.)
        elif case=="missing":
            q[T0+1:T0+5]=True; y[T0+2:T0+4]=np.nan
    else: y[T0]+=70.
    return X*s,y*s,q

def construct(name,d,kw):
    if name=="PROTO-04": return LebreRestartConfidence(d,**kw)
    m=Lebre056D(d,variant="A" if name=="v0.55" else "D4",**kw)
    if name=="D4-clip": m._m1.clip=True
    if name=="fixed8": m._m1=DormantPrecisionParam(d,every=8,clip=True,ylags=3,nbands=3)
    return m

def run_one(X,y,q,name,kw):
    m=construct(name,X.shape[1],kw)
    f=np.empty(len(y)); core=np.empty(len(y))
    mask=np.zeros(len(y),bool)
    for t,(x,v,z) in enumerate(zip(X,y,q)):
        f[t]=m.predict(x).value
        core[t]=m._L_core
        mask[t]=bool(getattr(m,"shadow_used",False))
        m.observe(float(v) if np.isfinite(v) else None,bool(z))
    return f,core,mask,float(m.cost_per_step)

def suite(X,y,q,kw):
    out={}
    for name in models:
        f,c,on,cost=run_one(X,y,q,name,kw)
        if name=="v0.55": core=c
        else: assert np.array_equal(c,core)
        assert np.isfinite(f).all(),name
        out[name]=(f,on,cost)
    a=out["D4-clip"][0];b,on,_=out["PROTO-04"]
    # Release must never disturb the original point forecasts.
    assert np.array_equal(a[~on],b[~on])
    return out

def synth(task):
    case,seed,s=task
    X,y,q=make(case,seed,s)
    rr=suite(X,y,q,{})
    metric={}
    for name,(f,on,_) in rr.items():
        e=np.abs(f-y)/s
        a=e[T0+1:T0+25]
        good=np.asarray(e[T0+1:T0+49]<=.25*64,dtype=int)
        at=np.flatnonzero(np.convolve(good,np.ones(6,dtype=int),"valid")==6)
        metric[name]=dict(peak=float(np.nanmax(a)),mae24=float(np.nanmean(a)),mae_late=float(np.nanmean(e[T0+25:])),
                          recovery=int(at[0]+6) if len(at) else None,protected=int(on.sum()),protected24=int(on[T0+1:T0+25].sum()))
    if case=="control": assert not rr["PROTO-04"][1].any()
    return dict(case=case,seed=seed,scale=s,metrics=metric)

SHA={
"chilledwater_cleaned.csv":"8211aaf210379af50cbf7af87579d12414c3500d3e3f4dea725761c93a172bcd",
"hotwater_cleaned.csv":"9714f1e803c88f7efe294480e8a32c61317e84edc65ad55ea7e9fc3282e80fce",
"steam_cleaned.csv":"ea5956c49ed1d6cc1b611a752b5a9dc3bcd4d45ddcd674e53b3c41661a6d3b9b",
"weather.csv":"94dc014ebaf1b67488c8321936ad76e22628ed2ca9f30dfdbeda911b64026484",
"3_CAMELScl_streamflow_mm.zip":"ca281eed732e0181813976403da60c127c9487abb733a65c723a7ddc32383405",
"6_CAMELScl_precip_mswep.zip":"e0962196caf3ba3d62cb649113e224de4890c2ff5c71e37d50c111830fea07c1",
"12_CAMELScl_pet_hargreaves.zip":"c3ea31e5d0ed05197ce206d81d38d226a97c01f26f5b27ec22ab6b050ef6d09e",
"10_CAMELScl_tmean_cr2met.zip":"4b01cbcafdf8275e166ff26571e1b55af8aa88f0c77729b33a483a47d8466304"}
def source():
    for name,h in SHA.items():
        folder=ROOT/"media" if name.endswith(".csv") else ROOT/"data/external_v056/camels_cl"
        with (folder/name).open("rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==h,name
    allowed=set(D.series("validacao2"))
    D._permitida=lambda f,i:(f,i) in allowed
    for f,i in D.series("validacao2"):
        if f=="camels_cl":
            a,ref=D.carregar(f,i)
            yield f,i,a["X"],a["y"],a["q"],dict(season=a["season"],season2=a["season2"],reference=ref)
    media=ROOT/"media"
    weather=pd.read_csv(media/"weather.csv",parse_dates=["timestamp"])
    ids=[i for f,i in D.series("validacao2") if f=="bdg2"]
    for tp in sorted({x.split(":")[0] for x in ids}):
        p=media/f"{tp}_cleaned.csv"
        index=pd.read_csv(p,nrows=0).columns[0]
        names=[x.split(":")[1] for x in ids if x.startswith(tp+":")]
        t=pd.read_csv(p,index_col=0,parse_dates=True,usecols=[index]+names)
        for name in names:
            s=t[name];site=name.split("_")[0]
            w=weather[weather.site_id==site].drop_duplicates("timestamp",keep="first").set_index("timestamp").reindex(s.index)
            y=s.to_numpy(float,copy=True);y[y<0]=np.nan;y=_spike_filter(y,168)
            X,q=_ffill_inputs(w[["airTemperature","dewTemperature"]].to_numpy(float))
            yield "bdg2",f"{tp}:{name}",X,y,q,dict(season=24,season2=168,reference="seasonal")

def real(task):
    f,i,X,y,q,k=task;cut=len(y)//5
    rr=suite(X,y,q,k); a=np.abs(rr["v0.55"][0]-y)
    rms=float(np.sqrt(np.nanmean(a[:cut]**2)))
    metric={}
    for n,(z,on,cost) in rr.items():
        e=np.abs(z-y);ev=restart(y,q,cut,(a,e),rms) if f=="bdg2" else []
        windows=[]
        for r in ev:
            j=r["step"]
            pos=np.isfinite(y[j:j+24])&(y[j:j+24]>0)&~q[j:j+24]
            typ="sustained" if (pos[1:]&pos[:-1]).any() else ("pulse" if pos.sum()==1 else "intermittent")
            early=e[j+1:j+7]
            windows.append(dict(t=j,kind=typ,peak_ratio=r["ratio"],peak=r["candidate_peak"],
                                mae6=float(np.nanmean(early)) if np.isfinite(early).any() else None))
        metric[n]=dict(mse=float(np.nanmean(e[cut:]**2)),mae=float(np.nanmean(e[cut:])),protected=int(on[cut:].sum()),
                       cost_base=cost,events=windows)
    return dict(family=f,ident=i,metrics=metric)

def main():
    p=argparse.ArgumentParser();p.add_argument("mode",choices=("synth","real"));p.add_argument("output",type=Path)
    a=p.parse_args()
    tasks=[(c,s,k) for c in cases for s in range(24) for k in scales] if a.mode=="synth" else list(source())
    assert len(tasks)==(240 if a.mode=="synth" else 50)
    with ProcessPoolExecutor(8) as ex,a.output.open("w") as out:
        for r in ex.map(synth if a.mode=="synth" else real,tasks):
            print(json.dumps(r,ensure_ascii=False,allow_nan=False),file=out,flush=True)
if __name__=="__main__": main()

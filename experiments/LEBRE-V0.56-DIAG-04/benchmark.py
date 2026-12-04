import json, math, sys, platform
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
p = Path(__file__).resolve().parents[1]
for name in ("LEBRE-V0.56-PROTO-02","LEBRE-V0.56-PROTO-03"):
    sys.path.insert(0,str(p/name))
from lebre056.model056d import Lebre056D
from m1guard import Lebre056Guarded
from lebre056._core import CLIP_K

names=("v0.55","D4","D4-clip","D4-G")
cases=("zero","near_zero","quarantine","spike","regime","stable")
scales=(0.0001,1.,10000.)
def make(case,seed,scale):
    rng=np.random.default_rng(seed)
    n=1000; t=np.arange(n); X=rng.normal(size=(n,3))
    X[:,0] += 0.5*np.sin(t/17)
    eps=rng.normal(0,1,n)
    y=30+7*X[:,0]+2*np.sin(t/5)+eps
    q=np.zeros(n,dtype=bool)
    if case in {"zero","near_zero","quarantine"}:
        y[:400]=0 if case!="near_zero" else 1e-10+1e-13*eps[:400]
        if case=="quarantine":
            X[400:408,2]=np.nan
            q[400:408]=True
    elif case=="spike":
        y[400]+=220
    elif case=="regime":
        y[400:]=65-8*X[400:,0]+4*X[400:,1]+eps[400:]
    return X*scale,y*scale,q

def fit(X,y,q,name,kw,detail=True,start=400):
    A=Lebre056Guarded(X.shape[1],**kw) if name=="D4-G" else Lebre056D(X.shape[1],variant="A" if name=="v0.55" else "D4",**kw)
    if name=="D4-clip": A._m1.clip=True
    m=A._m1
    f=[]; core=[]; lag=0.; ratio=0.
    for t,(x,a,b) in enumerate(zip(X,y,q)):
        f.append(A.predict(x).value)
        if detail:
            core.append(A._L_core)
            if t>=start:
                if m.z is not None: lag=max(lag,float(np.max(np.abs(m.z[1:1+getattr(m,"K",2)]))))
                if m.e is not None and m.e2_core is not None:
                    B=max(math.sqrt(max(m.e2_core,0)),m._floor)
                    d=abs(m.e-A._L_core)
                    if B>0: ratio=max(ratio,d/B)
                    elif d!=0: ratio=float("inf")
        A.observe(None if not np.isfinite(a) else float(a),bool(b))
    f=np.asarray(f)
    out=dict(lag=lag,m1_ratio=ratio,rebases=getattr(m,"rebases",0),
        finite=int(np.isfinite(f).sum()),cost=A.cost_per_step)
    if not np.isfinite(f).all(): raise ValueError(f"nonfinite: {name}, {out}")
    if detail:
        if name in ("D4-clip","D4-G"): 
            assert ratio<=CLIP_K+1e-6,(ratio,name)
        if name=="D4-G": assert lag<=16+1e-9,(lag,name)
    return f,core,A.core.events,A.structure,out

def trial(job):
    case,seed,scale=job
    X,y,q=make(case,seed,scale)
    out={}
    for name in names:
        f,c,e,s,metrics=fit(X,y,q,name,{})
        if name=="v0.55":
            ref=(c,e,s)
            threshold=1.5*np.mean(abs(f[-200:]-y[-200:]))
        else:
            assert (c,e,s)==ref,(job,name)
        er=np.abs(f-y)
        first=401 if case=="spike" else 400
        rolling=np.convolve(er[first:first+200],np.ones(24)/24,"valid")
        rec=np.flatnonzero(rolling<=threshold)
        out[name]=dict(**metrics,mae=float(er[400:].mean()/scale), early=float(er[400:460].mean()/scale),
            peak=float(er[400:].max()/scale), early_peak=float(er[400:460].max()/scale),
            recovery=int(rec[0]+24) if len(rec) else None)
    return dict(case=case,seed=seed,scale=scale,metrics=out)
if __name__=="__main__":
    jobs=[(c,i,s) for c in cases for i in range(20) for s in scales]
    with ProcessPoolExecutor(6) as ex, open(sys.argv[1],"w") as fp:
        for v in ex.map(trial,jobs,chunksize=1):
            print(json.dumps(v,allow_nan=False),file=fp,flush=True)
    print(platform.python_version(),np.__version__,len(jobs))

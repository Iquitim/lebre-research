"""Common-trajectory paired replay of four output policies; no final data."""
import argparse, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/"LEBRE-V0.56-PROTO-04"))
from run_proto04 import make, construct, run_one, source, restart, T0, cases, scales
from graded import RestartWeight, core_without_m1, weighted_output, POLICIES

V=("D4-clip",)+POLICIES
def project(X,y,q,kw):
    m=construct("D4-clip",X.shape[1],kw)
    weights=RestartWeight()
    f=np.zeros((4,len(y))); active=np.zeros(len(y),dtype=bool)
    for j,(x,v,z) in enumerate(zip(X,y,q)):
        base=m.predict(x).value
        f[:,j]=base
        active[j]=weights.gate.remaining>0
        if active[j] and m._L!=m._L_core:
            core=core_without_m1(m)
            for n,case in enumerate(POLICIES,1): f[n,j]=weighted_output(base,core,weights.weight(case))
        obs=float(v) if np.isfinite(v) else None
        m.observe(obs,bool(z))
        weights.observe(obs,bool(z))
    assert np.isfinite(f).all()
    return f,active,float(m.cost_per_step)

def stress(case,seed,zeros,amp):
    X,y,q=make("control",seed,1.0)  # no original restart added
    y[T0]-=70.0                   # undo the control's one incidental spike
    y[T0:]+=14.0
    y[T0]*=amp
    y[T0-zeros:T0]=0.0
    if case=="pulse": y[T0+1:T0+78]=0.0
    if case=="missing":
        q[T0+1:T0+5]=True;y[T0+2:T0+4]=np.nan
    return X,y,q

def synthetic(task):
    panel,case,seed,scale,zeros,amp=task
    X,y,q=make(case,seed,scale) if panel=="legacy" else stress(case,seed,zeros,amp)
    f,active,cost=project(X,y,q,{})
    if case=="control": assert not active.any()
    out={}
    for name,z in zip(V,f):
        e=np.abs(z-y)/scale
        window=e[T0+1:T0+25]
        success=e[T0+1:T0+49]<=.25*64
        good=np.flatnonzero(np.convolve(success.astype(int),np.ones(6,int),"valid")==6)
        out[name]=dict(mae24=float(np.nanmean(window)),peak=float(np.nanmax(window)),
                       recovery=int(good[0]+6) if len(good) else None)
    return dict(panel=panel,case=case,seed=seed,scale=scale,zeros=zeros,amplitude=amp,
                active24=int(active[T0+1:T0+25].sum()),metrics=out)

def real(task):
    f,i,X,y,q,k=task;cut=len(y)//5
    f4,active,cost=project(X,y,q,k)
    yh,_,_,cost_a=run_one(X,y,q,"v0.55",k)
    assert np.isfinite(yh).all()
    ea=np.abs(yh-y);rms=float(np.sqrt(np.nanmean(ea[:cut]**2)))
    out={}
    for name,z in zip(V,f4):
        e=np.abs(z-y);ms=float(np.nanmean(e[cut:]**2))
        ev=restart(y,q,cut,(ea,e),rms) if f=="bdg2" else []
        out[name]=dict(mse=ms,mse_v055=float(np.nanmean(ea[cut:]**2)),cost_base=cost,
                       costs_v055=cost_a,events=[dict(step=a["step"],peak_ratio=a["ratio"]) for a in ev])
    return dict(family=f,ident=i,active=int(active[cut:].sum()),metrics=out)

def run(mode,p):
    if mode=="synth":
        tasks=[("legacy",c,s,k,80,1) for c in cases for s in range(24) for k in scales]
        tasks.extend(("stress",c,s,1.,length,amp) for c in ("pulse","sustained","missing")
                    for s in range(100,116) for length in (24,80) for amp in (1,2))
        assert len(tasks)==432
    else:
        tasks=list(source());assert len(tasks)==50
    with ProcessPoolExecutor(8) as pool,p.open("w") as out:
        for row in pool.map(synthetic if mode=="synth" else real,tasks):
            print(json.dumps(row,ensure_ascii=False,allow_nan=False),file=out,flush=True)
def main():
    ap=argparse.ArgumentParser();ap.add_argument("mode",choices=("synth","real"));ap.add_argument("output",type=Path)
    args=ap.parse_args();run(args.mode,args.output)
if __name__=="__main__":main()

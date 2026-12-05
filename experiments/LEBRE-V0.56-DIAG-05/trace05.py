"""Retrospective trace of the two recorded masked tail exceedances (VAL-05)."""
import sys, json, math, warnings
from pathlib import Path
from itertools import product
from copy import deepcopy
P=Path(__file__).resolve().parent
V=P.parent/"LEBRE-V0.56-VAL-05"
sys.path.insert(0,str(V))
from run05 import bdg,make,point,update,branch,verify
from run04 import core_without_m1
from lebre056._core import CLIP_K
import numpy as np

TARGETS={"chilledwater:Eagle_office_Norbert":5393,"hotwater:Eagle_public_Ola":5399}

def scalar(x):
    return float(x) if x is not None and math.isfinite(x) else None

def snapshot(m):
    a=m._m1
    ls=list(a.yobs)[::-1]
    lw=m.layer_weights
    m2=lw["s"]*lw["w"][1]+(1-lw["s"])*lw["h"][1] if m._R_def else 1.0
    raw=float(a.w @ a.z) if a.z is not None and a.n_rls>=len(a.z) else None
    bd=CLIP_K*max(math.sqrt(a.e2_core),a._floor) if a.e2_core is not None else None
    c=m.core._core
    return dict(core=m._L_core,reference=scalar(m._R),m1mix=m._L,raw=scalar(raw),clipped=scalar(a.e),
                m1w=lw["m1"],m2w=m2,dormant=a.dormant,lag=ls,clip_radius=scalar(bd),
                target_sd=scalar(getattr(a,"sdy",None)),input_min_sd=scalar(np.min(a.sd)) if a.sd is not None else None,
                regressors=None if a.z is None else [scalar(v) for v in a.z],
                contributions=None if raw is None else [scalar(v) for v in a.w*a.z],
                rls=int(getattr(a,"n_upd",a.n_rls)),core_quarantine=(c.t<=c.quar_until),
                structures=m.structure)

def diagnose(task, t, recorded):
    ident,X,y,q,kw=task
    trace=[]; ws=[]; W=warnings.showwarning
    ctx=["prefix",0,"predict"]
    def warn(message,cat,filename,lineno,*args,**kwargs):
        ws.append(dict(path=Path(filename).name,line=lineno,warning=str(message),ctx=ctx.copy()))
    with warnings.catch_warnings():
        warnings.simplefilter("always", RuntimeWarning)
        warnings.showwarning=warn
        st=make(X.shape[1],kw); sq=[]
        for j in range(t+1):
            ctx[:]=["prefix",j,"predict"]
            f=point(st,X[j])
            if j<len(y)//5 and np.isfinite(y[j]):sq.append((f[0]-y[j])**2)
            if j>=t-25:
                trace.append(dict(k=j-t,y=scalar(y[j]),x=X[j].tolist(),forecast=f,
                                  d4=snapshot(st[1]),v055=snapshot(st[0]),guard=st[2].weight("graded")))
            ctx[2]="observe"
            update(st,y[j],q[j])
        rms=float(np.sqrt(np.mean(sq)))
        ctx[:]=["baseline check",t,"branch"]
        expected=branch(st,X,y,q,t)
        scores={}; paths={}
        for held,quar,missing in product((False,True),repeat=3):
            tag=f"{int(held)}{int(quar)}{int(missing)}"
            S=deepcopy(st); rows=[]
            for k in range(1,25):
                j=t+k; ctx[:]=[tag,j,"predict"]
                x=X[t] if held and k<=4 else X[j]
                z=np.nan if missing and k in (2,3) else y[j]
                qq=bool((quar and k<=4) or q[j])
                f=point(S,x)
                row=dict(k=k,truth=scalar(y[j]),observed=scalar(z),quarantine=qq,x=x.tolist(),
                         forecasts=f,d4=snapshot(S[1]),v055=snapshot(S[0]),guard=S[2].weight("graded"),
                         core_only_output=core_without_m1(S[1]),remaining=S[2].gate.remaining)
                rows.append(row)
                ctx[2]="observe"
                update(S,z,qq)
                row["d4_rls_update"]=int(S[1]._m1.n_upd)-row["d4"]["rls"]
            F=np.array([a["forecasts"] for a in rows]).T
            if tag=="111": np.testing.assert_array_equal(F,expected)
            E=np.abs(F-y[t+1:t+25])
            a=np.nanmax(E,axis=1)
            score=dict(peaks=a.tolist(),steps=(np.nanargmax(E,axis=1)+1).tolist(),
                       ratios=(a/max(a[0],rms,1e-12)).tolist(),mae6=E[:,:6].mean(1).tolist())
            scores[tag]=score;paths[tag]=rows
        np.testing.assert_allclose(scores["111"]["peaks"],recorded["masked"]["peaks"],rtol=1e-13,atol=1e-10)
        np.testing.assert_allclose(scores["111"]["ratios"][2],recorded["masked"]["tail_grad"],rtol=1e-13)
    return dict(id=ident,t=t,rms=rms,prefix=trace,branches=paths,metrics=scores,warnings=ws)

def main():
    verify()
    import gzip
    with gzip.open(V/"recorded/events.jsonl.gz","rt") as f:
        rows={r["id"]:r for r in map(json.loads,f) if r["id"] in TARGETS}
    result=[]
    for task in bdg(TARGETS):
        ident=task[0]; t=TARGETS[ident]
        record=next(x for x in rows[ident]["events"] if x["t"]==t)
        result.append(diagnose(task,t,record))
    out=P/"trace.json"
    out.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")

if __name__=="__main__":main()

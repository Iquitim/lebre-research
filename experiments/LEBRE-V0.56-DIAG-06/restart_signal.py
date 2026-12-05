"""Retrospective causal screen. No fit, no changes to v0.55 or to point learning."""
import gzip,json,sys
from pathlib import Path
from copy import deepcopy
from concurrent.futures import ProcessPoolExecutor
import numpy as np
P=Path(__file__).resolve().parent; E=P.parent; V=E/"LEBRE-V0.56-VAL-06"
sys.path.insert(0,str(V))
from run06 import bdg,make,point,update,events,post,verify
from run04 import core_without_m1
RULES=("half_between","core_between","half_toward","core_toward","half_beyond","core_beyond")

def weights(pulse,base,core):
    toward=(abs(core-pulse)<abs(base-pulse))
    between=toward and min(base,core)<=pulse<=max(base,core)
    beyond=toward and base<core<=pulse
    return [(.5 if a else 1.) if i==0 else (0. if a else 1.) for a in (between,toward,beyond) for i in range(2)]

def one(task):
    ident,X,y,q,kw=task
    cut=len(y)//5; es=dict(events(y,q,cut))
    out=dict(id=ident,events=[])
    if not es:return out
    f=np.empty((3,len(y))); st=make(X.shape[1],kw)
    raw={};mask={}
    for j,(x,v,qq) in enumerate(zip(X,y,q)):
        f[:,j]=point(st,x)
        if j-1 in es:
            m=st[1]._m1; c=core_without_m1(st[1])
            raw[j-1]=dict(pulse=float(y[j-1]),core=c,base=float(f[1,j]),v055=float(f[0,j]),
                          graded=float(f[2,j]),m1_weight=float(st[1].layer_weights["m1"]),
                          hold=bool(q[j]),scale=float(np.sqrt(max(0.,m.e2_core))) if m.e2_core is not None else 0.)
        update(st,v,qq)
        if es.get(j,False):
            b=deepcopy(st); mm=point(b,X[j]);mask[j]=[float(v) for v in mm]+[core_without_m1(b[1])]
    rms=float(np.sqrt(np.nanmean((f[0,:cut]-y[:cut])**2)))
    for t,sus in es.items():
        a=raw[t]; truth=y[t+1]
        status="sustained" if sus else ("isolated" if np.all((y[t+1:t+25]==0)&~q[t+1:t+25]) else "other")
        if not np.isfinite(truth):
            continue
        e=np.abs(f[:,t+1:t+25]-y[t+1:t+25]); by=post(e,rms)
        den1=by["hour1"]["den"]; den24=by["peak24"]["den"]
        ww=weights(a["pulse"],a["base"],a["core"])
        guess=a["base"]+(1-np.asarray(ww))*(a["core"]-a["base"])
        later=float(np.nanmax(e[1,1:]))
        err=np.abs(guess-truth)
        r=dict(t=t,class_=status,den1=den1,den24=den24,truth=float(truth),obs=a,w=ww,
               errors=np.r_[e[:,0],err].tolist(),peak24=np.r_[np.nanmax(e,axis=1),np.maximum(err,later)].tolist())
        if sus:
            r["masked_first"]=[*mask[t],float(truth)]
        out["events"].append(r)
    return out

def summarize(data):
    events=[(r["id"],x) for r in data for x in r["events"]]
    out={}
    for s in ("all","sustained","isolated","other"):
        rows=[(i,x) for i,x in events if s=="all" or x["class_"]==s]
        sites=sorted({k.split(":")[1].split("_")[0] for k,x in rows})
        def stats(r):
            e=np.array([x["errors"] for _,x in r]); p=np.array([x["peak24"] for _,x in r]); 
            n1=np.array([x["den1"] for _,x in r])[:,None]; n24=np.array([x["den24"] for _,x in r])[:,None]
            if (e[:,1]/n1[:,0]).sum()==0:return None
            return dict(count=len(r),relative_normalized_mae=((e/n1).sum(0)/(e[:,1]/n1[:,0]).sum()).tolist(),
                        above_hour=((e/n1)>1.5).sum(0).tolist(),above_day=((p/n24)>1.5).sum(0).tolist(),
                        max_hour=(e/n1).max(0).tolist(),max_day=(p/n24).max(0).tolist(),
                        improved=(e<e[:,1:2]).sum(0).tolist(),worsened=(e>e[:,1:2]).sum(0).tolist())
        out[s]=dict(total=stats(rows),sites={site:stats([(k,x) for k,x in rows if k.split(":")[1].split("_")[0]==site]) for site in sites},
                    without_site={site:stats([(k,x) for k,x in rows if k.split(":")[1].split("_")[0]!=site]) for site in sites if len(sites)>1})
    return out

def main():
    C=verify()
    with (P/"events.jsonl").open("w") as f, ProcessPoolExecutor(8) as pool:
        for j,r in enumerate(pool.map(one,bdg(C["ids"])),1):
            print(json.dumps(r,allow_nan=False),file=f,flush=True)
            if j%10==0:print(j,len(C["ids"]),flush=True)
    rows=list(map(json.loads,(P/"events.jsonl").read_text().splitlines()))
    res=dict(rules=["v055","D4","graded",*RULES],stats=summarize(rows))
    (P/"signal_summary.json").write_text(json.dumps(res,indent=2,allow_nan=False)+"\n")
if __name__=="__main__":main()

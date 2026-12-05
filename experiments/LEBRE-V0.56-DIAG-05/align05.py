"""Post hoc same-window tail comparison, with exact VAL-05 masked replay check."""
import gzip,json,warnings
from pathlib import Path
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from trace05 import V,P,verify,bdg,make,point,update,branch

def work(a):
    task,record=a
    ident,X,y,q,kw=task
    t_to_old={x["t"]:x for x in record["events"] if x["kind"]=="sustained"}
    cut=len(y)//5
    st=make(X.shape[1],kw); f=np.empty((3,len(y))); rows=[]
    j=0
    seen=Counter()
    def capture(message,category,filename,lineno,*args,**kwargs):
        seen[(Path(filename).name,lineno,str(message),j,phase)]+=1
    with warnings.catch_warnings():
        warnings.simplefilter("always", RuntimeWarning)
        warnings.showwarning=capture
        for j,(x,z,qq) in enumerate(zip(X,y,q)):
            phase="natural"
            f[:,j]=point(st,x);update(st,z,qq)
            if j in t_to_old:
                phase="masked"
                raw=branch(st,X,y,q,j)
                e=np.abs(raw-y[j+1:j+25]);p=np.nanmax(e,axis=1)
                np.testing.assert_allclose(p,t_to_old[j]["masked"]["peaks"],rtol=1e-13,atol=1e-10)
                rows.append(dict(t=j,masked_peaks=p.tolist(),masked_steps=(np.nanargmax(e,axis=1)+1).tolist()))
    assert np.isfinite(f).all()
    rms=float(np.sqrt(np.nanmean((f[0,:cut]-y[:cut])**2)))
    for r in rows:
        t=r["t"];ee=np.abs(f[:,t+1:t+25]-y[t+1:t+25])
        r["normal_peaks"]=np.nanmax(ee,axis=1).tolist()
        r["normal_steps"]=(np.nanargmax(ee,axis=1)+1).tolist()
        for k in ("normal","masked"):
            p=np.asarray(r[k+"_peaks"]);r[k+"_ratio"]=(p/max(p[0],rms,1e-12)).tolist()
        r["original_normal_ratio"]=t_to_old[t]["tail_grad"]
    return dict(id=ident,events=rows,warnings=[[*k,n] for k,n in sorted(seen.items())])

def main():
    verify()
    with gzip.open(V/"recorded/events.jsonl.gz","rt") as f: old={r["id"]:r for r in map(json.loads,f) if any(x["kind"]=="sustained" for x in r["events"])}
    with (P/"aligned.jsonl").open("w") as f, ProcessPoolExecutor(8) as pool:
        for j,r in enumerate(pool.map(work,((t,old[t[0]]) for t in bdg(old))),1):
            print(json.dumps(r,allow_nan=False),file=f,flush=True)
            if j%15==0 or j==len(old):print(j,len(old),flush=True)
    rows=[dict(id=r["id"],**x) for r in map(json.loads,(P/"aligned.jsonl").read_text().splitlines()) for x in r["events"]]
    assert len(rows)==306
    ans={}
    for k in ("normal","masked"):
        for n,i in (("D4",1),("grad",2)):
            ans[k+"_"+n]={"worst":max(rows,key=lambda r:r[k+"_ratio"][i]),"exceed":sum(r[k+"_ratio"][i]>1.50 for r in rows)}
    (P/"aligned_summary.json").write_text(json.dumps(ans,indent=2)+"\n")
if __name__=="__main__":main()

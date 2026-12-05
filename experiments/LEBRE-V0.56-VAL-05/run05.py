"""Frozen paired replay; the selection labels never enter the model state."""
import argparse,json
from concurrent.futures import ProcessPoolExecutor
from cohort05 import P,BDG,load,digest
import numpy as np
from run04 import auc,bdg,make,point,update,branch

def strata(y,q,cut):
    nat,strong=auc(y,q,cut)
    good=np.isfinite(y)&~q
    for t in nat:
        sl=slice(t+1,t+25)
        if (good[sl] & (y[sl]==0)).all():
            kind="pulse"
        elif t in strong:
            kind="sustained"
        else:
            kind="other"
        yield t,kind,bool((~good[sl]).any())

def metrics(e,rms):
    peaks=np.nanmax(e,axis=1)
    d=max(float(peaks[0]),rms,1e-12)
    return {"peaks":peaks.tolist(),"tail_D4":float(peaks[1]/d),"tail_grad":float(peaks[2]/d)}

def run_one(task):
    ident,X,y,q,kw=task
    cut=len(y)//5
    events=list(strata(y,q,cut))
    row=dict(id=ident,site=ident.split(":")[1].split("_")[0],events=[],n_pred=0)
    if not events:return row
    wanted={t for t,k,_ in events if k=="sustained"}
    st=make(X.shape[1],kw); f=np.empty((3,len(y))); masked={}
    for j,(x,z,qq) in enumerate(zip(X,y,q)):
        f[:,j]=point(st,x)
        update(st,z,qq)
        if j in wanted:masked[j]=branch(st,X,y,q,j)
    if not np.isfinite(f).all() or any(not np.isfinite(x).all() for x in masked.values()):
        raise FloatingPointError((ident,"nonfinite forecast"))
    row["n_pred"]=3*(len(y)+24*len(masked))
    err=np.abs(f-y)
    rms=float(np.sqrt(np.nanmean(err[0,:cut]**2)))
    if not np.isfinite(rms):raise FloatingPointError((ident,"nonfinite warmup RMSE"))
    for t,k,gap in events:
        r=dict(t=t,kind=k,gap=gap,changed24=int(np.count_nonzero(f[1,t+1:t+25]!=f[2,t+1:t+25])),
               **metrics(err[:,t:t+24],rms))
        if k=="pulse":
            r["mae24"]=err[:,t+1:t+25].mean(1).tolist()
        if k=="sustained":
            r["mae6"]=err[:,t+1:t+7].mean(1).tolist()
            p=masked[t]; e=np.abs(p-y[t+1:t+25])
            r["masked"]=dict(mae6=e[:,:6].mean(1).tolist(),
                              changed24=int(np.count_nonzero(p[1]!=p[2])),**metrics(e,rms))
        row["events"].append(r)
    return row

def paired(events,key):
    counts=dict(events=len(events),meters=len({k for k,_,_ in events}),sites=len({s for _,s,_ in events}))
    by={}
    for _,s,x in events:
        by.setdefault(s,np.zeros(3))[:]+=x[key]
    if not by:return counts
    sites=sorted(by); a=np.stack([by[s] for s in sites]); tot=a.sum(0)
    def ratio(num,den):
        return float(num/den) if den>0 else None
    rng=np.random.default_rng(20261205)
    sums=a[rng.integers(0,len(a),(20000,len(a)))].sum(1)
    boot=np.divide(sums[:,2],sums[:,1],out=np.full(len(sums),np.inf),where=sums[:,1]>0)
    hi=float(np.quantile(boot,.95,method="higher"))
    changes=[x[key][2]-x[key][1] for _,_,x in events]
    return dict(**counts,ratio_D4=ratio(tot[2],tot[1]),ratio_v055=ratio(tot[2],tot[0]),
         upper95=hi if np.isfinite(hi) else None,improved=sum(c<0 for c in changes),
         worsened=sum(c>0 for c in changes),equal=sum(c==0 for c in changes),
         changed=sum(x["changed24"]>0 for _,_,x in events),
         per_site={s:dict(events=sum(z==s for _,z,_ in events),ratio_D4=ratio(v[2],v[1]),
                        leave_one_out_ratio=ratio(tot[2]-v[2],tot[1]-v[1])) for s,v in zip(sites,a)})

def tail(events):
    if not events:return dict(events=0,worst_D4=None,worst_grad=None)
    ans=dict(events=len(events),changed=sum(x["changed24"]>0 for _,_,x in events))
    for c in ("D4","grad"):
        k,s,x=max(events,key=lambda e:e[2]["tail_"+c])
        ans["worst_"+c]=dict(id=k,site=s,t=x["t"],ratio=x["tail_"+c])
        ans["exceed_"+c]=sum(z["tail_"+c]>1.5 for _,_,z in events)
    return ans

def aggregate(rows):
    natural=[(r["id"],r["site"],x) for r in rows for x in r["events"]]
    pulses=[a for a in natural if a[2]["kind"]=="pulse"]
    sustained=[a for a in natural if a[2]["kind"]=="sustained"]
    masked=[(k,s,dict(t=x["t"],**x["masked"])) for k,s,x in sustained]
    a,b,c=paired(pulses,"mae24"),paired(sustained,"mae6"),paired(masked,"mae6")
    n,m=tail(natural),tail(masked)
    def cov(x,e,n,s):return x["events"]>=e and x["meters"]>=n and x["sites"]>=s
    def chk(x,k,f,default=False):
        x=x.get(k)
        return f(x) if x is not None else default
    g=dict(pulse_coverage=cov(a,50,15,5),pulse_benefit=chk(a,"ratio_D4",lambda x:x<=.95) and chk(a,"upper95",lambda x:x<1.),
           sustained_coverage=cov(b,20,8,3),sustained_mae=chk(b,"upper95",lambda x:x<=1.05),
           masked_coverage=cov(c,20,8,3),masked_mae=chk(c,"upper95",lambda x:x<=1.05),
           natural_tail=n.get("exceed_grad")==0,masked_tail=m.get("exceed_grad")==0,
           finite=True)
    return dict(meters_audited=len(rows),meters_replayed=sum(r["n_pred"]>0 for r in rows),
      n_pred=sum(r["n_pred"] for r in rows),pulse=a,sustained=b,masked=c,
      natural_tail=n,masked_tail=m,natural_with_gap=tail([a for a in natural if a[2]["gap"]]),
      criteria=g,passes=all(g.values()))

def verify():
    lines=(P/"FREEZE.sha256").read_text().splitlines()
    assert {x.split()[1] for x in lines}=={"PREREG.md","COHORT.json","cohort05.py","run05.py","test05.py"}
    for line in lines:
        h,p=line.split();assert digest(P/p)==h,p
    c=load(P/"COHORT.json")
    for k,h in c["sha256"].items():assert digest(BDG/k)==h,k
    return c

def main():
    ap=argparse.ArgumentParser();ap.add_argument("mode",choices=("run","verify","audit"));ap.add_argument("--workers",type=int,default=8)
    args=ap.parse_args(); C=verify()
    R=P/"results"
    if args.mode=="run":
        R.mkdir(exist_ok=False)
        with (R/"events.jsonl").open("w") as f, ProcessPoolExecutor(args.workers) as pool:
            for n,r in enumerate(pool.map(run_one,bdg(C["ids"])),1):
                print(json.dumps(r,allow_nan=False),file=f,flush=True)
                if n%10==0 or n==len(C["ids"]):print(f"{n}/{len(C['ids'])}",flush=True)
    elif args.mode=="verify":
        print("Frozen cohort and files verified");return
    rows=[json.loads(l) for l in (R/"events.jsonl").read_text().splitlines()]
    assert [r["id"] for r in rows]==C["ids"]
    ans=json.dumps(aggregate(rows),indent=2,allow_nan=False)+"\n"
    out=R/"RESULTADO.json"
    if args.mode=="audit":assert out.read_text()==ans
    else:out.write_text(ans)
if __name__=="__main__":main()

"""Frozen VAL-06 for identical post-restart horizons and a disjoint onset score."""
import argparse,json,sys,warnings
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
from pathlib import Path
import numpy as np
from cohort06 import P,input_hashes,sha
sys.path.insert(0,str(P.parent/"LEBRE-V0.56-VAL-04"))
from run04 import bdg,make,point,update,branch

def events(y,q,cut):
    good=np.isfinite(y)&~q
    z=0
    for t,value in enumerate(y):
        if z>=24 and good[t] and value>0 and t>=cut and t+24<len(y):
            yy=y[t+1:t+25];g=good[t+1:t+25]
            if np.isfinite(yy).sum()>=12:
                p=g&(yy>0)
                yield t,bool(p[:6].all() and p.sum()>=12)
        z=z+1 if good[t] and value==0 else 0

def errors(f,y):
    return np.abs(f-y)
def post(e,rms):
    assert e.shape==(3,24)
    p=np.nanmax(e,axis=1)
    def stats(a):
        d=max(float(a[0]),rms,1e-12) if np.isfinite(a[0]) else None
        return dict(abs=[float(v) if np.isfinite(v) else None for v in a],
                    ratio=(a/d).tolist() if d is not None else None,den=d)
    return dict(hour1=stats(e[:,0]),peak24=stats(p),steps=(np.nanargmax(e,axis=1)+1).tolist())

def one(task):
    id,X,y,q,kw=task
    cut=len(y)//5; es=dict(events(y,q,cut))
    row=dict(id=id,site=id.split(":")[1].split("_")[0],events=[],predictions=0,warning_types={})
    if not es:return row
    st=make(X.shape[1],kw);f=np.empty((3,len(y))); z={}
    notes=Counter()
    def capture(msg,cat,file,line,*a,**kw):
        notes[f"{Path(file).name}:{line}: {msg}"]+=1
    with warnings.catch_warnings():
        warnings.simplefilter("always",RuntimeWarning)
        warnings.showwarning=capture
        for j,(x,v,qq) in enumerate(zip(X,y,q)):
            f[:,j]=point(st,x)
            update(st,v,qq)
            if es.get(j,False):
                z[j]=branch(st,X,y,q,j)
    if not np.isfinite(f).all() or any(not np.isfinite(a).all() for a in z.values()):
        raise FloatingPointError(f"Nonfinite point prediction: {id}")
    row["predictions"]=3*(len(y)+24*len(z))
    row["warning_types"]=dict(notes)
    rms=float(np.sqrt(np.nanmean((f[0,:cut]-y[:cut])**2)))
    assert np.isfinite(rms)
    for t,sustained in es.items():
        assert f[1,t]==f[2,t],(id,t,"guard affected onset before observing pulse")
        onset=errors(f[:,t],y[t])
        e=errors(f[:,t+1:t+25],y[t+1:t+25])
        n=post(e,rms)
        r=dict(t=t,sustained=sustained,onset_abs=onset.tolist(),
               onset_ratio=(onset/max(float(onset[0]),rms,1e-12)).tolist(),
               normal=n,changed=int(np.count_nonzero(f[1,t+1:t+25]!=f[2,t+1:t+25])))
        if sustained:
            ee=errors(z[t],y[t+1:t+25]);m=post(ee,rms)
            r["masked"]=m
            r["normal_mae6"]=e[:,:6].mean(1).tolist()
            r["masked_mae6"]=ee[:,:6].mean(1).tolist()
            r["fixed_normal_anchor"]={k:(np.asarray(m[k]["abs"])/n[k]["den"]).tolist() for k in ("hour1","peak24")}
            r["masked_change_peak"]=(np.asarray(m["peak24"]["abs"])-n["peak24"]["abs"]).tolist()
        row["events"].append(r)
    return row

def tail(es,branch_name,key,fixed=False):
    rows=[]
    for a,e in es:
        d=e[branch_name][key]
        rr=e["fixed_normal_anchor"][key] if fixed else d["ratio"]
        if rr is not None:
            rows.append((a,e,rr,d["abs"]))
    out=dict(scored=len(rows))
    for i,name in ((1,"D4"),(2,"graded")):
        def fmt(row):
            a,e,rr,aa=row
            return dict(id=a,t=e["t"],ratio=rr[i],abs=aa[i],abs_v055=aa[0],
                 peak_hour=int(e[branch_name]["steps"][i]) if key=="peak24" else 1)
        failures=[fmt(r) for r in rows if r[2][i]>1.5]
        out[name]=dict(exceed=len(failures),failures=failures,
              worst=fmt(max(rows,key=lambda r:r[2][i])) if rows else None)
    return out

def sum_scores(rows):
    es=[(r["id"],e) for r in rows for e in r["events"]]
    pair=[(a,e) for a,e in es if e["sustained"]]
    sites={a.split(":")[1].split("_")[0] for a,e in pair}
    pairs=dict(events=len(pair),meters=len({a for a,e in pair}),sites=len(sites))
    def med(es,path):
        return np.median([e[path] for _,e in es],axis=0).tolist() if es else None
    per={}
    for k in ("gas","water","irrigation"):
        e=[(a,o) for a,o in es if a.split(":")[0]==k]
        pe=[(a,o) for a,o in pair if a.split(":")[0]==k]
        # Absolute comparisons by utility only, since consumption units may differ.
        per[k]=dict(meters=sum(r["id"].startswith(k+":") for r in rows),events=len(e),paired=len(pe),
             onset_median_abs=med(e,"onset_abs"),natural_mae6_median=med(pe,"normal_mae6"),
             masked_mae6_median=med(pe,"masked_mae6"),masked_minus_normal_peak_median=med(pe,"masked_change_peak"))
    warnings={r["id"]:r["warning_types"] for r in rows if r["warning_types"]}
    panels={}
    for label,ee,k in (("all_natural",es,"normal"),("paired_natural",pair,"normal"),("paired_masked",pair,"masked"),
                       ("paired_masked_natural_anchor",pair,"masked")):
        panels[label]={h:tail(ee,k,h,fixed=label.endswith("anchor")) for h in ("hour1","peak24")}
    return dict(meters=len(rows),meters_with_events=sum(bool(r["events"]) for r in rows),
      events=len(es),natural_event_site_count=len({a.split(":")[1].split("_")[0] for a,e in es}),
      pairs=pairs,coverage_pass=pairs["events"]>=20 and pairs["meters"]>=8 and pairs["sites"]>=3,
      n_finite_predictions=sum(r["predictions"] for r in rows),warnings=warnings,
      onset_median_ratio=med(es,"onset_ratio"),onset_above_1p5=sum(e["onset_ratio"][1]>1.5 for _,e in es),
      by_utility=per,panels=panels)

def verify():
    files={}
    for x in (P/"FREEZE.sha256").read_text().splitlines():
        h,p=x.split();assert sha(P/p)==h,p;files[p]=h
    assert set(files)=={"PREREG.md","COHORT.json","cohort06.py","run06.py","test06.py"}
    C=json.loads((P/"COHORT.json").read_text())
    assert input_hashes()==C["hashes"]
    assert len(C["ids"])==len({i.split(":")[1] for i in C["ids"]})
    return C

def main():
    ap=argparse.ArgumentParser();ap.add_argument("mode",choices=("verify","run","audit"));args=ap.parse_args()
    C=verify();dest=P/"results"
    if args.mode=="verify":
        print("Frozen code and data match.");return
    if args.mode=="run":
        dest.mkdir(exist_ok=False)
        with (dest/"events.jsonl").open("w") as out, ProcessPoolExecutor(8) as pool:
            for j,r in enumerate(pool.map(one,bdg(C["ids"])),1):
                print(json.dumps(r,allow_nan=False),file=out,flush=True)
                if j%10==0 or j==len(C["ids"]):print(j,len(C["ids"]),flush=True)
    rows=[json.loads(l) for l in (dest/"events.jsonl").read_text().splitlines()]
    assert [r["id"] for r in rows]==C["ids"]
    ans=json.dumps(sum_scores(rows),ensure_ascii=False,indent=2,allow_nan=False)+"\n"
    output=dest/"RESULTADO.json"
    if args.mode=="audit":assert output.read_text()==ans
    else:output.write_text(ans)
if __name__=="__main__":main()

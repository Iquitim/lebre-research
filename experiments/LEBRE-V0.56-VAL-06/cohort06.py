"""Audit eligibility and freeze public-source identifiers before forecasting."""
import gzip,hashlib,json,re,subprocess,tarfile
from pathlib import Path
import numpy as np
import pandas as pd
P=Path(__file__).resolve().parent
ROOT=P.parent.parent
MEDIA=ROOT/"media"
BASE="0d2fd3c32f8e4a110fd557f111b91a6fa197bab3"
KINDS=("gas","water","irrigation")
WEATHER="94dc014ebaf1b67488c8321936ad76e22628ed2ca9f30dfdbeda911b64026484"
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def input_hashes():
    h={"weather.csv":WEATHER}
    for k in KINDS:
        pointer=(MEDIA/f"{k}.pointer").read_text()
        a=re.fullmatch(r"version https://git-lfs.github.com/spec/v1\noid sha256:([0-9a-f]{64})\nsize (\d+)\n",pointer)
        assert a,k
        p=MEDIA/f"{k}_cleaned.csv"
        assert p.stat().st_size==int(a[2]),k
        h[p.name]=a[1]
    for f,v in h.items():assert sha(MEDIA/f)==v,f
    return h

def audit(names):
    pats=sorted(map(re.escape,(s.encode("ascii") for s in names)),key=len,reverse=True)
    rx=re.compile(rb"(?<![A-Za-z0-9_])(?:"+b"|".join(pats)+rb")(?![A-Za-z0-9_])")
    found=set();n=0
    skip={".pdf",".png",".jpg",".jpeg",".webp",".ico",".mp4",".npz",".npy",".zip",".parquet",".woff",".woff2"}
    with subprocess.Popen(["git","archive",BASE],cwd=ROOT,stdout=subprocess.PIPE) as sub:
        with tarfile.open(fileobj=sub.stdout,mode="r|") as t:
            for m in t:
                if not m.isfile():continue
                ext=Path(m.name).suffix
                if ext.lower() in skip or m.name.endswith(".tar.gz"):continue
                raw=t.extractfile(m).read()
                if ext==".gz":raw=gzip.decompress(raw)
                n+=1
                found.update(x.decode("ascii") for x in rx.findall(raw))
        assert sub.wait()==0
    return found,n

def stage():
    hashes=input_hashes()
    w=pd.read_csv(MEDIA/"weather.csv",usecols=["site_id"])
    sites=set(w.site_id)
    ids=[]; counts={}
    for k in KINDS:
        count=valid=pos=0
        for x in pd.read_csv(MEDIA/f"{k}_cleaned.csv",index_col=0,chunksize=512):
            ok=np.isfinite(x)&(x>=0)
            count+=len(x); valid+=ok.sum();pos+=(ok&(x>0)).sum()
        cols=[i for i in valid.index if i.split("_")[0] in sites and valid[i]/count>=.9 and pos[i]/count>=.05]
        counts[k]={"raw":len(valid),"coverage":len(cols)}
        ids.extend((k,i) for i in cols)
    found,n=audit({i for k,i in ids})
    for k in KINDS: counts[k]["new"]=sum(j==k and i not in found for j,i in ids)
    ordered=sorted(((k,i) for k,i in ids if i not in found),key=lambda x:hashlib.sha256(("VAL06-20261205|"+":".join(x)).encode("ascii")).hexdigest())
    chosen=[];used=set()
    for k in KINDS:counts[k]["selected"]=0
    for k,i in ordered:
        if i in used or counts[k]["selected"]>=50:continue
        used.add(i);chosen.append(f"{k}:{i}");counts[k]["selected"]+=1
    return dict(base=BASE,hashes=hashes,counts=counts,excluded_buildings=sorted(found),
                audit_paths=n,ids=chosen,weather_sites=len(sites))

if __name__=="__main__":print(json.dumps(stage(),ensure_ascii=False,indent=2))

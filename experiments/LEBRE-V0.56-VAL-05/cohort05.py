"""Rebuild untouched BDG2 IDs using metadata, auditable against the pinned repo."""
import gzip, re, sys, subprocess, json
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/"LEBRE-V0.56-VAL-04"))
from cohort04 import E,ROOT,BDG,SHA,digest,load,metadata_bdg
import pandas as pd
import numpy as np

BASE="93a31f7529076734bceb21030272995552dd89ff"
def build():
    prior=metadata_bdg()
    assert prior==load(E/"LEBRE-V0.56-VAL-04/COHORT.json")["bdg2"]
    picks=[]
    for kind in ("chilledwater","hotwater","steam"):
        n=cov=nz=0
        for table in pd.read_csv(BDG/f"{kind}_cleaned.csv",index_col=0,chunksize=512):
            n+=len(table); cov+=table.notna().sum(); nz+=(table.fillna(0)!=0).sum()
        picks.extend(f"{kind}:{c}" for c in cov[(cov/n>=.9)&(nz/n>=.5)].index)
    assert len(set(picks))==766
    p=np.random.default_rng(5203).permutation(sorted(picks)).tolist()
    assert p[355:415]==prior
    ids=p[415:]
    pat=re.compile(rb'(?<![A-Za-z0-9_])(?:'+b"|".join(map(re.escape,(i.encode() for i in ids)))+rb')(?![A-Za-z0-9_])')
    entries=subprocess.check_output(["git","ls-tree","-rz","--name-only",BASE],cwd=ROOT).decode().strip("\0").split("\0")
    skip={".pdf",".png",".jpg",".jpeg",".webp",".ico",".mp4",".npz",".npy",".zip",".parquet",".woff",".woff2"}
    matches={}; scanned=0
    for rel in entries:
        f=ROOT/rel
        if f.suffix.lower() in skip or rel.endswith(".tar.gz"): continue
        assert f.is_file(),rel
        raw=gzip.open(f,"rb").read() if rel.endswith(".gz") else f.read_bytes()
        scanned+=1
        for id in sorted(set(pat.findall(raw))):
            matches.setdefault(id.decode(),[]).append(rel)
    result=[i for i in ids if i not in matches]
    assert len(ids)==351 and len(set(result))==len(result)
    return dict(base=BASE,positions=[415,765],candidates=len(ids),scanned_paths=scanned,
                excluded=matches,ids=result,sha256=SHA)

if __name__=="__main__": print(json.dumps(build(),indent=2,ensure_ascii=False))

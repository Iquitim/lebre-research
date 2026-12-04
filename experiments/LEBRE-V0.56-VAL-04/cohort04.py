"""Build independent cohorts using coverage counts and recorded identifiers only."""
from pathlib import Path
import gzip,hashlib,json,re,sys,zipfile
import numpy as np
import pandas as pd
P=Path(__file__).resolve().parent
E=P.parent
ROOT=E.parent
BDG=ROOT/"media"
GB=BDG/"camels_gb_v1.zip"
PERIOD=pd.date_range("1990-01-01","2014-12-31",freq="D")
GB_COLS=("discharge_spec","rainfall","pet","temperature")
SHA={
 "chilledwater_cleaned.csv":"8211aaf210379af50cbf7af87579d12414c3500d3e3f4dea725761c93a172bcd",
 "hotwater_cleaned.csv":"9714f1e803c88f7efe294480e8a32c61317e84edc65ad55ea7e9fc3282e80fce",
 "steam_cleaned.csv":"ea5956c49ed1d6cc1b611a752b5a9dc3bcd4d45ddcd674e53b3c41661a6d3b9b",
 "weather.csv":"94dc014ebaf1b67488c8321936ad76e22628ed2ca9f30dfdbeda911b64026484",
}
def digest(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def load(p):
    return json.loads(p.read_text())
def gb_map(z):
    ids={}
    pat=re.compile(r"CAMELS_GB_hydromet_timeseries_(\d+)_\d+-\d+\.csv$",re.I)
    for member in z.namelist():
        m=pat.search(member)
        if m:
            id=m[1]; assert id not in ids
            ids[id]=member
    assert len(ids)==671,len(ids)
    return ids
def gb_data(z,member):
    with z.open(member) as fd:
        a=pd.read_csv(fd,usecols=["date",*GB_COLS],parse_dates=["date"]).set_index("date")
    assert a.index.is_unique
    a=a.reindex(PERIOD)
    a.loc[a["discharge_spec"]<0,"discharge_spec"]=np.nan
    return a
def metadata_bdg():
    for f,h in SHA.items(): assert digest(BDG/f)==h,f
    picks=[]
    for kind in ("chilledwater","hotwater","steam"):
        n=cov=nz=0
        for table in pd.read_csv(BDG/f"{kind}_cleaned.csv",index_col=0,chunksize=512):
            n+=len(table);cov+=table.notna().sum();nz+=(table.fillna(0)!=0).sum()
        picks.extend(f"{kind}:{c}" for c in cov[(cov/n>=.9)&(nz/n>=.5)].index)
    assert len(set(picks))==len(picks)==766
    perm=np.random.default_rng(5203).permutation(sorted(picks)).tolist()
    v52=load(E/"LEBRE-V0.52-DATA-01/SPLIT_V052.json")["bdg2"]
    v56=load(E/"LEBRE-V0.56-DATA-01/SPLIT_V056.json")["bdg2"]
    v2=load(E/"LEBRE-V0.56-DATA-01/SPLIT_V056_VAL2.json")["bdg2"]
    v3=load(E/"LEBRE-V0.56-VAL-03/COHORT.json")["cohort"]["bdg2"]
    assert sorted(perm[:5])==sorted(v52["development"]) and sorted(perm[5:35])==sorted(v52["held_out"])
    assert sorted(perm[205:235])==sorted(v56["validacao"])
    assert sorted(perm[235:265])==sorted(v56["final"])
    assert sorted(perm[265:295])==sorted(v2["validacao2"])
    assert perm[295:355]==v3
    ids=perm[355:415]
    for p in sorted(E.glob("LEBRE-V0.5*-DATA-*/*SPLIT*.json")):
        x=load(p).get("bdg2") or {}; vals=set()
        for v in x.values():
            if isinstance(v,list):vals.update(a for a in v if isinstance(a,str))
        assert not vals.intersection(ids),p
    for d in E.glob("LEBRE-V0.56-*"):
        if d==P: continue
        for p in d.rglob("*"):
            if not p.is_file() or not (p.suffix in (".json",".jsonl") or p.name.endswith(".jsonl.gz")): continue
            if p.name=="SPLIT_V056.json": continue
            raw=gzip.open(p,"rt",encoding="utf8").read() if p.suffix==".gz" else p.read_text(encoding="utf8")
            assert not any(json.dumps(i) in raw for i in ids),p
    return ids
def build():
    bdg=metadata_bdg()
    with zipfile.ZipFile(GB) as z:
        by=gb_map(z)
        eligible=[]
        for i,m in sorted(by.items()):
            a=gb_data(z,m)
            if np.isfinite(a.to_numpy(float)).mean(0).min()>=.95:eligible.append(i)
    assert len(eligible)>=30
    gb=np.random.default_rng(2026120407).permutation(eligible)[:30].tolist()
    return dict(schema=1,bdg2=bdg,camels_gb=gb,gb_eligible=len(eligible),
                sha256={**SHA,GB.name:digest(GB)})
if __name__=="__main__":print(json.dumps(build(),indent=2,ensure_ascii=False))

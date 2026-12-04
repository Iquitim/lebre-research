"""Metadata-only cohort builder; external reserve values are never retained or modeled."""
import hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
E=HERE.parent; ROOT=E.parent
CLDIR=ROOT/"data/external_v056/camels_cl"
CLFILES=("3_CAMELScl_streamflow_mm.zip","6_CAMELScl_precip_mswep.zip",
    "12_CAMELScl_pet_hargreaves.zip","10_CAMELScl_tmean_cr2met.zip")
HASHES=("ca281eed732e0181813976403da60c127c9487abb733a65c723a7ddc32383405",
    "e0962196caf3ba3d62cb649113e224de4890c2ff5c71e37d50c111830fea07c1",
    "c3ea31e5d0ed05197ce206d81d38d226a97c01f26f5b27ec22ab6b050ef6d09e",
    "4b01cbcafdf8275e166ff26571e1b55af8aa88f0c77729b33a483a47d8466304")
KIND=("chilledwater","hotwater","steam")
MEDIA=ROOT/"media"
MEDIAHASH={
    "chilledwater_cleaned.csv":"8211aaf210379af50cbf7af87579d12414c3500d3e3f4dea725761c93a172bcd",
    "hotwater_cleaned.csv":"9714f1e803c88f7efe294480e8a32c61317e84edc65ad55ea7e9fc3282e80fce",
    "steam_cleaned.csv":"ea5956c49ed1d6cc1b611a752b5a9dc3bcd4d45ddcd674e53b3c41661a6d3b9b",
    "weather.csv":"94dc014ebaf1b67488c8321936ad76e22628ed2ca9f30dfdbeda911b64026484",
}
def verify_sources():
    assert all(digest(MEDIA/f)==h for f,h in MEDIAHASH.items())
    assert all(digest(CLDIR/f)==h for f,h in zip(CLFILES,HASHES))
def digest(path):
    with path.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def load(p,h=None):
    if h: assert digest(p)==h,p
    return json.loads(p.read_text(encoding="utf8"))
def build():
    verify_sources()
    d=E/"LEBRE-V0.56-DATA-01"
    v52=load(E/"LEBRE-V0.52-DATA-01/SPLIT_V052.json")["bdg2"]
    v56=load(d/"SPLIT_V056.json","ec9bb01ea6dcb8bc177a55e7729081746b22fbcd86ca35297674e640d10604e3")
    v2=load(d/"SPLIT_V056_VAL2.json","7a80c2911cff967e1422cb2ad37b587967b818921f8102c00559b97555557d76")
    cl=v56["camels_cl"]["permutacao"]
    assert len(set(cl))==len(cl)==103
    assert cl[:30]==v56["camels_cl"]["final"] and cl[30:50]==v56["camels_cl"]["validacao"]
    assert sorted(cl[50:70])==sorted(v2["camels_cl"]["validacao2"])
    picks=[]
    for kind in KIND:
        cov=nz=0; n=0
        for table in pd.read_csv(MEDIA/f"{kind}_cleaned.csv",index_col=0,chunksize=512):
            cov=cov+table.notna().sum(); nz=nz+(table.fillna(0)!=0).sum(); n+=len(table)
        picks.extend(f"{kind}:{x}" for x in cov[(cov/n>=.90)&(nz/n>=.50)].index)
    assert len(set(picks))==len(picks)==v52["n_eligible"]==766
    perm=np.random.default_rng(5203).permutation(sorted(picks)).tolist()
    assert sorted(perm[:5])==sorted(v52["development"]) and sorted(perm[5:35])==sorted(v52["held_out"])
    assert sorted(perm[205:235])==sorted(v56["bdg2"]["validacao"])
    assert sorted(perm[235:265])==sorted(v56["bdg2"]["final"])
    assert sorted(perm[265:295])==sorted(v2["bdg2"]["validacao2"])
    head=set(perm[295:355])
    for v in (.53,.54,.55):
        ver=f"{v:.2f}"; paths=sorted(E.glob(f"LEBRE-V{ver}-DATA-*/*SPLIT*.json"))
        assert paths
        for p in paths:
            info=load(p).get("bdg2",{})
            found=set()
            for val in info.values():
                if isinstance(val,list): found.update(x for x in val if isinstance(x,str))
            assert not (head & found),p
    cohort={"camels_cl":cl[70:103],"bdg2":perm[295:355]}
    for p in E.glob("LEBRE-V0.56-*/*"):
        if p.parent==HERE or p.parent==d or p.suffix not in (".json",".jsonl"): continue
        if not (p.name.startswith("VAL") or "RESULTADO" in p.name or p.name in ("bacias.jsonl","predios.jsonl","medidor.jsonl")): continue
        raw=p.read_text(encoding="utf8")
        assert all(json.dumps(v) not in raw for group in cohort.values() for v in group),p
    return {"schema":1,"pool_counts":{"camels_cl":33,"bdg2":471},"cohort":cohort}
if __name__=="__main__":
    print(json.dumps(build(),indent=2))

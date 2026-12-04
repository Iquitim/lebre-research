"""Verify file fingerprints, coorte, point ratios, event counts, site interval and decision."""
from pathlib import Path
from collections import defaultdict
import gzip, json, math, hashlib
import numpy as np

P=Path(__file__).resolve().parent
D=P/"results"
def load(p):return json.loads(p.read_text())

def verify():
    for manifest in ("FREEZE.sha256","RESULTADOS.sha256"):
        for line in (P/manifest).read_text().splitlines():
            h,p=line.split()
            with (P/p).open("rb") as f:assert hashlib.file_digest(f,"sha256").hexdigest()==h,p
    cohort=load(P/"COHORT.json")
    with gzip.open(D/"series.jsonl.gz","rt") as f:rows=[json.loads(x) for x in f]
    result=load(D/"resultado.json");assert len(rows)==90
    for name in ("camels_gb","bdg2"):
        a=[r for r in rows if r["family"]==name]
        assert [r["id"] for r in a]==cohort[name]
        block=result["families"][name]
        assert block["n"]==len(a)
        for c in ("v0.55","D4-clip"):
            point=math.exp(sum(math.log(r["mse"]["graded"]/r["mse"][c]) for r in a)/len(a))
            assert math.isclose(point,block["comparisons"][c]["ratio"],rel_tol=1e-12)
    by_events={}
    bdg=[r for r in rows if r["family"]=="bdg2"]
    by={}
    for source,target in (("normal_events","normal_restart"),("missing_stress","missing_stress")):
        seq=[(r["id"],r["site"],e) for r in bdg for e in r[source]]
        v=result[target]
        assert v["events"]==len(seq) and v["meters"]==len({i for i,_,_ in seq}) and v["sites"]==len({s for _,s,_ in seq})
        assert v["exceed"]==sum(e["ratio"]>1.50 for _,_,e in seq)
        worst=max(seq,key=lambda t:t[2]["ratio"],default=None)
        if worst:assert v["worst"]==dict(id=worst[0],**worst[2])
        by_events[target]=seq
    gap=result["missing_stress"];nat=result["normal_restart"]
    for _,site,x in by_events["missing_stress"]:
        by.setdefault(site,np.zeros(3))[:] += x["mae6"]
    if by:
        v=np.stack(list(by.values())); ix=np.random.default_rng(2026120409).integers(0,len(v),(10000,len(v)))
        z=v[ix].sum(1); upper=np.quantile(z[:,2]/z[:,1],.95)
        assert math.isclose(gap["mae6_D4_upper95"],upper,rel_tol=1e-12)
    g=dict(finite=all(x["finite"] for x in rows),
           noninferiority=all(e["ic95"][1]<=1.02 for x in result["families"].values() for e in x["comparisons"].values()),
           natural_coverage=nat["meters"]>=10 and nat["sites"]>=3,natural_tail=nat["events"]>0 and nat["exceed"]==0,
           missing_coverage=gap["meters"]>=8 and gap["sites"]>=3 and gap["events"]>=20,
           missing_mae=gap.get("mae6_D4_upper95",1e100)<=1.05,missing_tail=gap["events"]>0 and gap["exceed"]==0)
    assert g==result["criteria"] and all(g.values())==result["passes"]
    print("90 identificadores, hashes, pontos, estresse por site e veredito conferidos.")
if __name__=="__main__":verify()

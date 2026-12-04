"""Validate archived point estimates and decision from summaries, without raw data."""
import gzip
import hashlib
import json
import math
from pathlib import Path
from statistics import median

D=Path(__file__).resolve().parent
R=D/"results"

def check_hashes(manifest):
    for line in (D/manifest).read_text().splitlines():
        h,f=line.split()
        assert hashlib.sha256((D/f).read_bytes()).hexdigest()==h,f

def main():
    check_hashes("FREEZE.sha256")
    check_hashes("RESULTADOS.sha256")
    with gzip.open(R/"series.jsonl.gz","rt",encoding="utf8") as f:
        rows=[json.loads(l) for l in f]
    s=json.loads((R/"resultado.json").read_text())
    cohort=json.loads((D/"COHORT.json").read_text())["cohort"]
    labels=["D4-clip/v0.55","D4-clip/RLS-ARX","v0.55/RLS-ARX"]
    for fam,ids in cohort.items():
        rr=[r for r in rows if r["family"]==fam]
        assert [r["id"] for r in rr]==ids
        for j,label in enumerate(labels):
            a,b=label.split("/")
            for r in rr:
                assert math.isclose(r["ratios"][j],r["mse"][a]/r["mse"][b],rel_tol=1e-10)
            g=math.exp(sum(math.log(max(r["ratios"][j],1e-12)) for r in rr)/len(rr))
            assert math.isclose(g,s["families"][fam][label]["geo"],rel_tol=1e-12)
    ref=labels[0]
    med_cost=median(r["cost"]["D4-clip"]/r["cost"]["v0.55"] for r in rows)
    bdg=[r for r in rows if r["family"]=="bdg2"]
    worst=max(bdg,key=lambda x:x["ratios"][0])
    tail=[r for r in bdg if r["worst_restart"] is not None]
    et=max((r["worst_restart"]["ratio"] for r in tail),default=math.inf)
    sites=len({r["id"].split(":")[1].split("_")[0] for r in tail})
    assert len(tail)==s["restart"]["meters"] and sites==s["restart"]["sites"]
    assert sum(r["restart_event_count"] for r in tail)==s["restart"]["events"]
    assert math.isclose(med_cost,s["median_cost_clip_to_baseline"],rel_tol=1e-12)
    criteria=dict(V1_basin=s["families"]["camels_cl"][ref]["ic95"][1]<1,
                  V2_building=s["families"]["bdg2"][ref]["ic95"][1]<=1.02,
                  finite=all(r["finite"] for r in rows),cost=med_cost<=1.25,
                  worst_meter=worst["ratios"][0]<=1.25,restart_coverage=len(tail)>=10 and sites>=3,
                  restart_peak=et<=1.5)
    assert criteria==s["criteria"] and all(criteria.values())==s["passes"]
    print(f"{len(rows)} séries, hashes, pontos e decisão conferidos. ICs exigem replay.")
if __name__=="__main__":
    main()

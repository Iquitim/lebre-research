"""Infrastructure staging only. Uses frozen fit, scoring, aggregation and cohort rules."""
import argparse, json
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from cohort04 import P,BDG,digest,load,SHA
from run04 import FAMS,basins,bdg,run_one,verify,aggregate

def phase(fam):
    # The first phase needs only the frozen BDG2-specific manifest.
    for line in (P/"BDG_FREEZE.sha256").read_text().splitlines():
        h,f=line.split()
        assert digest(P/f)==h
    m=load(P/"COHORT_BDG.json")
    assert m["sha256"]==SHA
    for f,h in m["sha256"].items():assert digest(BDG/f)==h
    if fam=="bdg2":
        ids=m[fam]
    else:
        full=verify()
        assert full["bdg2"]==m["bdg2"]
        ids=full[fam]
    fi=FAMS.index(fam)
    dest=P/"partial";dest.mkdir(exist_ok=True)
    assert not (dest/f"{fam}.jsonl").exists()
    a=list((basins if fi==0 else bdg)(ids))
    assert len(a)==(30 if fi==0 else 60) and [x[0] for x in a]==ids
    bb=[]
    with (dest/f"{fam}.jsonl").open("w") as out,ProcessPoolExecutor(8) as pool:
        for row,b in pool.map(run_one,[(fam,fi,j,z) for j,z in enumerate(a)]):
            print(json.dumps(row,allow_nan=False),file=out,flush=True)
            bb.append(b);print(fam,len(bb),flush=True)
    np.save(dest/f"{fam}.npy",np.array(bb))

def compose():
    C=verify()
    dest=P/"results";dest.mkdir(exist_ok=False)
    rows=[];boot=[]
    for fam in FAMS:
        f=P/"partial"/f"{fam}.jsonl"
        seq=[json.loads(l) for l in f.read_text().splitlines()]
        assert [x["id"] for x in seq]==C[fam]
        b=np.load(f.with_suffix(".npy"))
        assert len(b)==len(seq)
        rows.extend(seq);boot.extend(b)
    with (dest/"series.jsonl").open("w") as out:
        for v in rows:print(json.dumps(v,allow_nan=False),file=out)
    (dest/"resultado.json").write_text(json.dumps(aggregate(rows,boot),indent=2,allow_nan=False)+"\n")

if __name__=="__main__":
    pa=argparse.ArgumentParser();pa.add_argument("mode",choices=(*FAMS,"compose"))
    args=pa.parse_args()
    if args.mode=="compose":compose()
    else:phase(args.mode)

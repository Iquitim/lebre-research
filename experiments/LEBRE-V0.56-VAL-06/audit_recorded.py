"""Audit the recorded metrics without access to the raw time series."""
import gzip,json,math
from run06 import P,sum_scores

def main():
    ids=json.loads((P/"COHORT.json").read_text())["ids"]
    with gzip.open(P/"recorded/events.jsonl.gz","rt") as f:
        rows=[json.loads(l) for l in f]
    assert [x["id"] for x in rows]==ids
    for r in rows:
        for a in r["events"]:
            assert a["onset_abs"][1]==a["onset_abs"][2]
            for h in ("hour1","peak24"):
                n=a["normal"][h]
                if n["den"] is not None:
                    assert all(math.isclose(e/n["den"],z,rel_tol=1e-13) for e,z in zip(n["abs"],n["ratio"]))
                if a["sustained"]:
                    m=a["masked"][h]
                    assert all(math.isclose(e/m["den"],z,rel_tol=1e-13) for e,z in zip(m["abs"],m["ratio"]))
                    assert all(math.isclose(e/n["den"],z,rel_tol=1e-13) for e,z in zip(m["abs"],a["fixed_normal_anchor"][h]))
    with gzip.open(P/"recorded/RESULTADO.json.gz","rt") as f:
        assert json.load(f)==sum_scores(rows)
    print("Audit OK: IDs, disjoint onset, ratios in both arms, common anchors, and saved aggregate.")
if __name__=="__main__":main()

"""Audit the key arithmetic and the matched-horizon diagnostic summaries."""
from pathlib import Path
import json,gzip
import numpy as np
P=Path(__file__).resolve().parent

def main():
    c=json.loads((P/"case_summary.json").read_text())
    f=json.loads((P/"factors.json").read_text())
    a=json.loads((P/"aligned_summary.json").read_text())
    for r,z in zip(c,f,strict=True):
        assert r["id"]==z["id"] and r["t"]==z["t"]
        h=r["first_hour"]; y=h["forecasts"]; m=h["D4_components"]
        np.testing.assert_array_equal(y,z["results"]["D4/ondemand"]["out"])
        np.testing.assert_array_equal(y[0],z["results"]["v055/fixed8"]["out"][1])
        np.testing.assert_allclose(y[2],y[1]+(1-h["guard"])*(h["core_only_output"]-y[1]),rtol=1e-14)
        assert m["raw"]==m["clipped"] and abs(m["core"]-m["raw"])<m["clip_radius"]
        assert r["warnings"]==[]
        for x in ("000","100"):
            q=("001","010","011") if x=="000" else ("101","110","111")
            for b in q:
                assert r["metrics"][b]["peaks"][1:]==r["metrics"][x]["peaks"][1:]
    rows=[dict(id=r["id"],**e) for r in map(json.loads,gzip.decompress((P/"aligned.jsonl.gz").read_bytes()).decode().splitlines()) for e in r["events"]]
    assert len(rows)==306 and len({(r["id"],r["t"]) for r in rows})==306
    for k in ("normal","masked"):
        for n,i in (("D4",1),("grad",2)):
            assert a[k+"_"+n]=={"worst":max(rows,key=lambda r:r[k+"_ratio"][i]),"exceed":sum(r[k+"_ratio"][i]>1.50 for r in rows)}
    print("Cases, matched-horizon counts and saved arithmetic verified.")
if __name__=="__main__":main()

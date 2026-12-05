"""Verify against VAL-06 records and summarize local before/after numerical effects."""
from collections import Counter
from pathlib import Path
import json,gzip,numpy as np
from restart_signal import P,V,summarize,RULES

def main():
    data=list(map(json.loads,(P/"events.jsonl").read_text().splitlines()))
    with gzip.open(V/"recorded/events.jsonl.gz","rt") as f:
        old={r["id"]:{e["t"]:e for e in r["events"] if e["normal"]["hour1"]["den"] is not None} for r in map(json.loads,f)}
    for r in data:
        obs=old[r["id"]];assert set(obs)=={e["t"] for e in r["events"]}
        for e in r["events"]:
            a=obs[e["t"]]["normal"]
            np.testing.assert_array_equal(e["errors"][:3],a["hour1"]["abs"])
            np.testing.assert_array_equal(e["peak24"][:3],a["peak24"]["abs"])
    s=summarize(data)
    assert json.loads((P/"signal_summary.json").read_text())["stats"]==s
    t=s["all"]["total"]; alone=s["isolated"]["total"]; rules={}
    for i,n in enumerate(RULES,3):
        gate=dict(gain=t["relative_normalized_mae"][i]<=.95,
           isolated=alone is not None and alone["relative_normalized_mae"][i]<=1.05,
           tail=t["above_hour"][i]==0 and t["above_day"][i]==0)
        rules[n]=dict(gates=gate,qualified=all(gate.values()))
    (P/"decision.json").write_text(json.dumps(rules,indent=2)+"\n")
    a,b=[json.loads((P/(m+".json")).read_text()) for m in ("before","after")]
    numeric={}
    for ident in a:
        n=ident.replace(":","_")
        x,y=[np.load(P/(m+"_"+n+".npy")) for m in ("before","after")]
        counter=lambda d:dict(Counter(w["file"]+": "+w["text"] for w in d["warnings"]))
        numeric[ident]=dict(warnings_before=counter(a[ident]),warnings_after=counter(b[ident]),
             changed_forecasts=(x!=y).sum(0).tolist(),max_delta=np.abs(x-y).max(0).tolist(),
             mse_before=a[ident]["mse"],mse_after=b[ident]["mse"],
             equal_structures=a[ident]["structures"]==b[ident]["structures"],
             equal_structure_events=a[ident]["structure_events"]==b[ident]["structure_events"])
    (P/"numeric_summary.json").write_text(json.dumps(numeric,indent=2)+"\n")
    print("Verified the prior VAL-06 metrics, exploratory decision, and paired numeric replay.")

if __name__=="__main__":main()

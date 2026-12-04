import json
from leitura import linhas
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent
def rows(name): return [json.loads(x) for x in linhas(p/name)]
s=rows("sintetico.jsonl")
assert len(s)==360
for condition in dict.fromkeys(x["case"] for x in s):
    print(condition)
    r=[x["metrics"] for x in s if x["case"]==condition]
    for k in r[0]:
        print(k, "MAE", round(np.median([x[k]["mae"] for x in r]),3),
         "MAE60",round(np.median([x[k]["early"] for x in r]),3),
         "worst",round(max(x[k]["peak"] for x in r),3),
         "recovery",round(np.median([x[k]["recovery"] or 201 for x in r]),1),
         "censored",sum(x[k]["recovery"] is None for x in r),
         "rebases",sum(x[k]["rebases"] for x in r),
         "lag",round(max(x[k]["lag"] for x in r),3),
         "maxM1",round(max(x[k]["m1_ratio"] for x in r),3),
         "cost/A",round(np.median([x[k]["cost"]/x["v0.55"]["cost"] for x in r]),3))
for fn in ("medidor.jsonl","bacias.jsonl","predios.jsonl"):
    real=rows(fn)
    if not real: continue
    print(fn,len(real))
    def ratios(k): return np.array([x["metrics"][k]["mse"]/x["metrics"]["v0.55"]["mse"] for x in real])
    for k in real[0]["metrics"]:
        a=ratios(k)
        print(k,"geo MSE/A",np.exp(np.log(a).mean()),"worse n",sum(a>1),"max",max(a),"cost/A",np.median([x["metrics"][k]["cost"]/x["metrics"]["v0.55"]["cost"] for x in real]))

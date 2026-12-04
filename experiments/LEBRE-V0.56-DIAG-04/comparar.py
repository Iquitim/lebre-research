"""Estabilidade reamostrando séries (não considera dependência entre séries nem dentro de cada série)."""
import json
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent
def run(file,n):
    rows=[json.loads(s) for s in (p/file).read_text().splitlines()]
    assert len(rows)==n
    s=[r["metrics"] for r in rows]
    ix=np.random.default_rng(1947105).integers(0,n,(10000,n))
    def compute(num,den):
        a=np.array([np.log(x[num]["mse"]/x[den]["mse"]) for x in s])
        print(file,num,den,len(a),round(float(np.exp(a.mean())),5),np.quantile(np.exp(a[ix].mean(axis=1)),[.025,.975]).round(5))
    for k in ("D4","D4-clip","D4-G"): compute(k,"v0.55")
    compute("D4-G","D4-clip")
for filename,n in [("bacias.jsonl",20),("predios.jsonl",30)]:
    run(filename,n)

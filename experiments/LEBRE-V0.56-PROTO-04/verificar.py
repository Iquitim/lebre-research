"""Check reviewed development replay reference points and sample size."""
import gzip
import json
from math import isclose
from pathlib import Path

P=Path(__file__).resolve().parent
E=P.parent
def lines(p):
    if p.is_file():
        return p.read_text().splitlines()
    with gzip.open(str(p)+".gz","rt",encoding="utf-8") as fd:
        return fd.read().splitlines()

R=[json.loads(l) for l in lines(P/"desenvolvimento.jsonl")]
S=[json.loads(l) for l in lines(P/"sintetico.jsonl")]
ref={}
for filename in ("bacias.jsonl","predios.jsonl"):
    p=E/"LEBRE-V0.56-DIAG-04"/filename
    for row in map(json.loads,lines(p)):
        ref[row["family"],row["series"]]=row["metrics"]
assert len(S)==240
assert len(set((r["case"],r["seed"],r["scale"]) for r in S))==240
assert len(R)==50
for x in R:
    orig=ref.pop((x["family"],x["ident"]))
    for name in ("v0.55","D4-clip"):
        assert isclose(x["metrics"][name]["mse"],orig[name]["mse"],rel_tol=1e-9,abs_tol=1e-11),(x["ident"],name)
assert not ref
print("240 sintéticas distintas; 50 baselines reais reproduzidas.")

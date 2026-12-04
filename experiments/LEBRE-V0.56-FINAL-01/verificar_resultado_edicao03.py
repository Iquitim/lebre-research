"""Aggregates, naming of chosen cohort, and recorded decision; no raw data."""
import json, math
from pathlib import Path
from statistics import median

D=Path(__file__).resolve().parent
def read(p): return json.loads(p.read_text(encoding="utf8"))
R=read(D/"RESULTADO_EDICAO03.json")
S=read(D.parent/"LEBRE-V0.56-DATA-01/SPLIT_V056.json")
C=R["criterios"]
A=R["adendo02"]
cohort={f:set(map(str,S[f]["final"])) for f in ("camels_cl","bdg2")}
cohort["camels_br"]=set(map(str,S["camels_br"]["reservadas"]))
for f in ("eolica","solar"):cohort[f]={d["nome"] for d in S[f]["reservadas"]}
rows=R["series"]
assert len(rows)==93 and len({(r["familia"],r["ident"]) for r in rows})==93
for f,ids in cohort.items():
    group=[r for r in rows if r["familia"]==f]
    assert {r["ident"] for r in group}==ids,f
    F=R["familias"][f]
    assert len(group)==F["n"] and math.isclose(math.exp(sum(math.log(r["razao"]) for r in group)/len(group)),F["geo"],rel_tol=1e-12)
    for m in ("A","D4"):
        assert F[f"placebo_{m}"]==sum(r[f"placebo_{m}"] for r in group)
P=C["R2_placebo"]
for m in ("A","D4"):assert P[m]==sum(r[f"placebo_{m}"] for r in rows)
assert P["n"]==93
assert math.isclose(C["R4_mediana"],median(r["custo_razao"] for r in rows))
assert all(((R["familias"][f]["ic95"][1]<=1.02) for f in cohort))==C["R1"]
assert (P["D4_sup"]<=.10 and P["D4"]<=P["A"])==C["R2"]
assert (C["R3_nan"]==0)==C["R3"]
assert (C["R4_mediana"]<=1.25)==C["R4"]
assert (C["R5_bytes"]<=131072)==C["R5"]
assert (R["familias"]["camels_cl"]["ic95"][1]<1)==C["R6"]
w=max([r for r in rows if r["familia"]=="bdg2"],key=lambda r:r["razao"])
assert w==A["pior_medidor"] and (w["razao"]<=1.25)==C["R7"]
r=A["pior_retomada"]
assert bool(A["medidores"]>=10 and A["sites"]>=3 and r and r["worst"]["ratio"]<=1.5)==C["R8"]
assert (all(C[f"R{i}"] for i in range(1,9)))==A["elegivel_para_recomendar_promocao"]
print("93 séries, principais agregados e decisão R1–R8 conferidos.")

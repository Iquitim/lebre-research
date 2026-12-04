"""Complete reporting only. Does not instantiate models or generate predictions."""
import json
import math
from pathlib import Path
import numpy as np
import run_adendo03 as ed

D=ed.D
P=D/"preds"
def checked_predictions():
    lst=(D/"PREDICOES_EDICAO03.sha256").read_text().splitlines()
    assert len(lst)==186
    seen=set()
    for line in lst:
        h,f=line.split()
        p=D/f
        assert p.parent==P and p.suffix in (".npz",".json") and p not in seen
        assert ed.old.digest(p)==h
        seen.add(p)
    assert len(list(P.glob("*.json")))==len(list(P.glob("*.npz")))==93

def analysis_without_undefined_short_quantiles():
    # Strict narrow replacement on the frozen original analyzer; no changes to criteria.
    f=D/"final_analise.py"
    s=f.read_text()
    oldnew=[
       ("logs_c.append(math.log(pc))", "logs_c.append(math.log(pc) if math.isfinite(pc) and pc > 0 else math.nan)"),
       ("razao_curta=pc", "razao_curta=(pc if math.isfinite(pc) else None)"),
       ("curta_geo=float(np.exp(np.mean(logs_c)))", "curta_geo=(float(np.exp(np.mean(logs_c))) if np.isfinite(logs_c).all() else None)"),
       ("curta_ic95=[float(np.exp(np.quantile(Rc, 0.025))), float(np.exp(np.quantile(Rc, 0.975)))]",
        "curta_ic95=([float(np.exp(np.quantile(Rc, 0.025))), float(np.exp(np.quantile(Rc, 0.975)))] if len(Rc) else None)"),
       ("{d['curta_geo']:.3f}", "{d['curta_geo']}"),
    ]
    for a,b in oldnew:
        assert s.count(a)==1,a
        s=s.replace(a,b)
    ctx=dict(__file__=str(f),__name__="final_analise_relatada")
    exec(compile(s,str(f),"exec"),ctx)
    ctx["main"]()
    return ed.read(D/"FINAL_RESULTADO.json")

def main():
    pf=ed.edition_preflight()
    assert pf["allowed"]
    checked_predictions()
    rec=analysis_without_undefined_short_quantiles()
    dados=ed.old.setup()  # import only; FrozenClip is not instantiated
    ts=dados.series("final")
    assert {(f,str(i)) for f,i in ts}=={(r["familia"],r["ident"]) for r in rec["series"]}
    rows=[ed.old.tail_for("bdg2",ed.read(p)["ident"],p,dados) for p in sorted(P.glob("bdg2__*.json"))]
    eligible=[x for x in rows if x["worst"] is not None]
    sites=len({v["ident"].split(":")[1].split("_")[0] for v in eligible})
    peak=max(eligible,key=lambda x:x["worst"]["ratio"],default=None)
    bdg=[s for s in rec["series"] if s["familia"]=="bdg2"]
    worst=max(bdg,key=lambda x:x["razao"])
    cr=rec["criterios"]
    assert all(math.isfinite(f["geo"]) and len(f["ic95"])==2 and all(map(math.isfinite,f["ic95"])) for f in rec["familias"].values())
    prior=cr.pop("PROMOVIDA")
    cr.update(R7=worst["razao"]<=1.25,R8=bool(len(eligible)>=10 and sites>=3 and peak["worst"]["ratio"]<=1.5))
    rec["adendo02"]=dict(candidata="D4-clip (rótulo D4 nos campos históricos)",pior_medidor=worst,
        medidores=len(eligible),sites=sites,eventos=sum(v["events"] for v in eligible),pior_retomada=peak,
        elegivel_para_recomendar_promocao=bool(prior and cr["R7"] and cr["R8"]))
    rec["edicao03"]=dict(revised_series={"eolica":8,"solar":8},manifest_sha256=ed.old.digest(ed.MAN),
        note="Avaliação em edição atualizada. Janela curta indefinida reportada como null, sem alterar critérios ou previsões.",
        familias_janela_curta_indefinida=[k for k,v in rec["familias"].items() if v["curta_geo"] is None or v["curta_ic95"] is None])
    (D/"FINAL_RESULTADO_EDICAO03.json").write_text(json.dumps(rec,indent=2,ensure_ascii=False,allow_nan=False)+"\n")
if __name__=="__main__": main()

"""Pré-voo e execução única da reserva final, preservando R1–R6 e acrescentando R7–R8."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import os
import sys

import numpy as np

import final_run as old
import final_analise as analysis
D=Path(__file__).resolve().parent
E=D.parent; ROOT=E.parent
VAL=E/"LEBRE-V0.56-VAL-03"
SPLIT=E/"LEBRE-V0.56-DATA-01/SPLIT_V056.json"
COUNTS={"camels_cl":30,"bdg2":30,"eolica":8,"solar":8,"camels_br":17}
SPLIT_SHA="ec9bb01ea6dcb8bc177a55e7729081746b22fbcd86ca35297674e640d10604e3"
RAW_REP={
    E/"LEBRE-V0.56-DATA-01/SNAPSHOT_SHA256SUMS.txt": ("data/external_v056/camels_cl/","data/external_v056/open_meteo/"),
    E/"LEBRE-V0.53-DATA-01/SNAPSHOT_SHA256SUMS.txt": ("data/external_v053/ons_fator/",),
    E/"LEBRE-V0.54-DATA-01/SNAPSHOT_SHA256SUMS.txt": ("data/external_v054/ons_fator_2026/",),
    ROOT/"data/external_v052/SHA256SUMS.txt": ("data/external_v052/bdg2/","data/external_v052/camels_br/"),
}
sys.path[:0]=[str(E/"LEBRE-V0.56-PROTO-02"),str(VAL)]
from lebre056.model056d import Lebre056D
from run import restart

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def verify_freeze():
    assert not sys.flags.optimize,"assertions must be enabled"
    for line in (D/"ADENDO02_FREEZE.sha256").read_text().splitlines():
        h,p=line.split(maxsplit=1)
        if digest(D/p)!=h: raise RuntimeError(f"Arquivo congelado alterado: {p}")
    if digest(SPLIT)!=SPLIT_SHA: raise RuntimeError("Sorteio final alterado")
    v=json.loads((VAL/"results/resultado.json").read_text())
    if not (v["passes"] and all(v["criteria"].values())): raise RuntimeError("VAL-03 não passou")

def expected_files():
    files={}
    for manifest,prefix in RAW_REP.items():
        for line in manifest.read_text().splitlines():
            h,p=line.split(maxsplit=1); p=p.lstrip("*")
            if p.startswith(prefix) and not p.endswith(("1_CAMELScl_attributes.zip","01_CAMELS_BR_attributes.zip")):
                assert p not in files
                files[p]=h
    assert len(files)==58,len(files)
    return files

def preflight():
    verify_freeze()
    missing=[]; mismatch=[]; verified=[]; extra=[]
    files=expected_files()
    for rel,expected in files.items():
        p=ROOT/rel
        if not p.is_file(): missing.append(rel)
        else:
            got=digest(p)
            if got!=expected: mismatch.append(dict(path=rel,expected=expected,actual=got))
            else: verified.append(rel)
    for rel in ("data/external_v053/ons_fator","data/external_v054/ons_fator_2026"):
        p=ROOT/rel
        if p.exists(): extra.extend(sorted(x.relative_to(ROOT).as_posix() for x in p.iterdir() if x.relative_to(ROOT).as_posix() not in files))
    return dict(required=len(files),verified=verified,missing=missing,mismatch=mismatch,extra=extra,
                allowed=not(missing or mismatch or extra))

class FrozenClip(Lebre056D):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        if kwargs.get("variant")=="D4":
            assert self._m1.clip is False
            self._m1.clip=True

def setup():
    # Reutilizar o executor histórico; a substituição é só a classe candidata acima.
    old.proto=lambda:FrozenClip
    old.COMMIT="D4-clip@6967ad095645d2ea162cbf8e798ccc209b58b62b"
    import dados_v056
    return dados_v056

def tail_for(fam,ident,base,Dados):
    with np.load(base.with_suffix(".npz")) as z:
        y=z["y"]; cut=len(y)//5
        e1=np.abs(z["A"]-y); e2=np.abs(z["D4"]-y)
        good=np.isfinite(y[:cut])
        if not good.any(): raise RuntimeError(f"sem alvos no aquecimento: {ident}")
        rms=float(np.sqrt(np.mean(e1[:cut][good]**2)))
        original,d2=Dados.carregar(fam,ident)
        assert np.array_equal(original["y"],y,equal_nan=True)
        q=original["q"]
        ev=restart(y,q,cut,(e1,e2),rms)
    return dict(ident=ident,events=len(ev),worst=max(ev,key=lambda x:x["ratio"],default=None))

def execute(workers):
    p=preflight()
    print(json.dumps(p,ensure_ascii=False),flush=True)
    if not p["allowed"]: raise SystemExit("Bloqueado antes de carregar alvos ou gerar previsões: snapshots incompletos ou divergentes.")
    if (D/"preds").exists() or (D/"FINAL_RESULTADO_ADENDO02.json").exists():
        raise SystemExit("Execução única: já há resultados ou execução iniciada.")
    Dados=setup()
    ts=Dados.series("final")
    assert Counter(f for f,_ in ts)==COUNTS and len(set(ts))==93
    v3=json.loads((VAL/"COHORT.json").read_text())["cohort"]
    assert all(i not in v3.get(f,[]) for f,i in ts)
    old.OUT.mkdir()
    jobs=[(pair,fi,j) for fi,f in enumerate(old.FAMILIAS) for j,pair in enumerate(x for x in ts if x[0]==f)]
    with ProcessPoolExecutor(workers) as pool:
        for pair,status in pool.map(old.job,jobs):
            if not status.startswith("ok "): raise RuntimeError((pair,status))
            print(pair[0],status,flush=True)
    paths=lambda fam:sorted(old.OUT.glob(f"{fam}__*.json"))
    assert all(len(paths(f))==n for f,n in COUNTS.items())
    # O analisador histórico usa 'D4' como rótulo interno; neste replay significa D4-clip.
    analysis.main()
    original=D/"FINAL_RESULTADO.json"
    report=json.loads(original.read_text())
    rows=[tail_for("bdg2",json.loads(p.read_text())["ident"],p,Dados) for p in paths("bdg2")]
    eligible=[v for v in rows if v["worst"] is not None]
    sites=len({v["ident"].split(":")[1].split("_")[0] for v in eligible})
    peak=max(eligible,key=lambda x:x["worst"]["ratio"],default=None)
    bdg=[s for s in report["series"] if s["familia"]=="bdg2"]
    worst=max(bdg,key=lambda x:x["razao"])
    cr=report["criterios"]
    prior=cr.pop("PROMOVIDA")
    cr.update(R7=worst["razao"]<=1.25,R8=bool(len(eligible)>=10 and sites>=3 and peak["worst"]["ratio"]<=1.5))
    report["adendo02"]=dict(candidata="D4-clip (rótulo D4 nos campos históricos)",pior_medidor=worst,
        medidores=len(eligible),sites=sites,eventos=sum(v["events"] for v in eligible),pior_retomada=peak,
        elegivel_para_recomendar_promocao=bool(prior and cr["R7"] and cr["R8"]))
    (D/"FINAL_RESULTADO_ADENDO02.json").write_text(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)+"\n")
    print(json.dumps(report["adendo02"],ensure_ascii=False),flush=True)

def main():
    pa=argparse.ArgumentParser()
    mode=pa.add_mutually_exclusive_group(required=True)
    mode.add_argument("--verificar-insumos",action="store_true")
    mode.add_argument("--executar",action="store_true")
    pa.add_argument("--workers",type=int,default=6)
    args=pa.parse_args()
    if args.executar: execute(args.workers)
    else:
        p=preflight(); print(json.dumps(p,indent=2,ensure_ascii=False))
        if not p["allowed"]: raise SystemExit(2)
if __name__=="__main__":
    main()

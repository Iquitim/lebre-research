"""Re-edition preflight, no-fit schema audit and sealed replay."""
from pathlib import Path
import argparse, json, sys
from datetime import datetime, timezone
from urllib.parse import urlencode

import numpy as np
import pandas as pd

import run_adendo02 as old
D=old.D
ROOT=old.ROOT
MAN=D/"EDICAO03.json"
EXEC_SUM=D/"ADENDO03_FREEZE.sha256"
REV_ONS="data/external_v054/ons_fator_2026/FATOR_CAPACIDADE-2_2026_09.csv"
FIELDS=["din_instante","nom_usina_conjunto","val_geracaoverificada"]
VARS={
    "eolica":{"wind_speed_100m":"km/h","wind_direction_100m":"°","wind_speed_10m":"km/h","temperature_2m":"°C"},
    "solar":{"shortwave_radiation":"W/m²","direct_normal_irradiance":"W/m²","cloud_cover":"%","temperature_2m":"°C"},
}
DATES={"eolica":("2024-01-01","2025-12-31"),"solar":("2026-01-01","2026-09-30")}
EXPECTED=old.expected_files
ORIGINAL_PREFLIGHT=old.preflight
def read(p):
    return json.loads(p.read_text(encoding="utf8"))

def dategrid(a,b):
    return pd.date_range(a,b+" 23:00",freq="h")

def read_ons(files,names):
    tables=[]
    for path in files:
        for part in pd.read_csv(path,sep=";",decimal=".",usecols=FIELDS,chunksize=100_000,
                               dtype={"val_geracaoverificada":"float64"}):
            tables.append(part.loc[part["nom_usina_conjunto"].isin(names),FIELDS])
    df=pd.concat(tables,ignore_index=True)
    df["din_instante"]=pd.to_datetime(df["din_instante"])
    if df["din_instante"].dt.tz is not None:
        raise ValueError("timestamp ONS com fuso inesperado; carregador original usa hora local sem tz")
    if not (df["din_instante"]==df["din_instante"].dt.floor("h")).all():
        raise ValueError("grão ONS não é horário")
    return df

def pivot_ons(files, names, hours):
    df=read_ons(files,names)
    df=df[(df.din_instante>=hours[0])&(df.din_instante<=hours[-1])]
    return df.pivot_table(index="din_instante", columns="nom_usina_conjunto",values="val_geracaoverificada").reindex(hours)

def audit(retrieved_utc=None):
    old.verify_freeze()
    orig=EXPECTED()
    s=read(old.SPLIT)
    revised={}
    for fam in DATES:
        a,b=DATES[fam]; timetable=dategrid(a,b)
        for u in s[fam]["reservadas"]:
            safe="".join(c if c.isalnum() else "_" for c in u["nome"])
            rel=f"data/external_v056/open_meteo/{fam}_{safe}.json"; file=ROOT/rel
            j=read(file); h=j["hourly"]
            q=dict(latitude=f'{u["lat"]:.4f}',longitude=f'{u["lon"]:.4f}',start_date=a,end_date=b,
                   hourly=",".join(VARS[fam]),timezone="America/Sao_Paulo")
            assert j["timezone"]=="America/Sao_Paulo" and j["utc_offset_seconds"]==-10800,rel
            assert abs(j["latitude"]-float(q["latitude"]))<=.35 and abs(j["longitude"]-float(q["longitude"]))<=.35,rel
            assert pd.DatetimeIndex(pd.to_datetime(h["time"])).equals(timetable),rel
            assert {k:j["hourly_units"][k] for k in VARS[fam]}==VARS[fam],rel
            coverage={}
            for k in VARS[fam]:
                x=np.asarray(h[k],float); assert len(x)==len(timetable),rel
                c=float(np.isfinite(x).mean()); assert c>=.95,(rel,k,c)
                coverage[k]=c
            revised[rel]=dict(source="https://archive-api.open-meteo.com/v1/archive?"+urlencode(q),
                prior_sha256=orig[rel],sha256=old.digest(file),bytes=file.stat().st_size,site=u["nome"],hours=len(timetable),
                first=str(timetable[0]),last=str(timetable[-1]),units=VARS[fam],coverage=coverage,
                calendar_tz=j["timezone"],grid_lat=j["latitude"],grid_lon=j["longitude"])
    sep=dategrid("2026-09-01","2026-09-30")
    sites=[x["nome"] for x in s["solar"]["reservadas"]]
    file=ROOT/REV_ONS
    x=read_ons([file],sites)
    assert len(x)>0 and x["din_instante"].between(sep[0],sep[-1]).all()
    xx=x.pivot_table(index="din_instante",columns="nom_usina_conjunto",values="val_geracaoverificada").reindex(sep)
    assert set(xx.columns)==set(sites)
    ratios={n:float(np.isfinite(xx[n]).mean()) for n in sites}
    assert min(ratios.values())>=.90,ratios
    revised[REV_ONS]=dict(source="https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/fator_capacidade_2_di/"+file.name,
        prior_sha256=orig[REV_ONS],sha256=old.digest(file),bytes=file.stat().st_size,units="MW",
        hours=len(sep),first=str(sep[0]),last=str(sep[-1]),coverage=ratios)
    assert len(revised)==17
    return dict(schema=1,retrieved_utc=retrieved_utc or datetime.now(timezone.utc).isoformat(timespec="seconds"),
                original_other_files=41, revised=revised)

def verify_frozen():
    for line in EXEC_SUM.read_text().splitlines():
        h,f=line.split()
        if old.digest(D/f)!=h: raise ValueError(f"artefato da edição alterado: {f}")

def edition_preflight():
    verify_frozen()
    book=read(MAN)
    fixed=EXPECTED()
    authorized={p for p in fixed if "/external_v056/open_meteo/" in p}|{REV_ONS}
    assert set(book["revised"])==authorized and len(authorized)==17
    for rel,meta in book["revised"].items():
        if fixed[rel]!=meta["prior_sha256"]: raise ValueError(rel)
        fixed[rel]=meta["sha256"]
    old.expected_files=lambda:fixed.copy()
    try:
        return ORIGINAL_PREFLIGHT()
    finally:
        old.expected_files=EXPECTED

def prepare_and_run(workers):
    # All 58 input digests must match before selecting a series or issuing a forecast.
    p=edition_preflight()
    print(json.dumps(p,ensure_ascii=False),flush=True)
    if not p["allowed"]: raise SystemExit("pré-voo da edição 03 bloqueou a reserva inteira")
    if (D/"preds").exists() or (D/"FINAL_RESULTADO_ADENDO02.json").exists():
        raise SystemExit("Rodada já iniciada; não repetir previsões.")
    dados=old.setup()
    tasks=dados.series("final")
    fh=dados._f54()
    s=read(old.SPLIT)
    wh={fam:{u["nome"] for u in s[fam]["reservadas"]} for fam in DATES}
    saved={}
    def geracao_ons_escopo(files,hours):
        fam="eolica" if hours[0].year==2024 else "solar"
        if fam not in saved:
            saved[fam]=pivot_ons(files,wh[fam],hours)
        return saved[fam]
    fh.geracao_ons=geracao_ons_escopo
    dados._f54=lambda:fh
    raw=dados.carregar
    cache={}
    for fam,ident in tasks:
        cache[(fam,ident)]=raw(fam,ident)
    print(f"Insumos preparados: {len(cache)} em memória; iniciando previsões.",flush=True)
    # The original runner uses Linux fork (Python 3.12); workers inherit read-only series.
    dados.carregar=lambda fam,ident:cache[(fam,ident)]
    old.preflight=edition_preflight
    old.execute(workers)
    rec=read(D/"FINAL_RESULTADO_ADENDO02.json")
    rec["edicao03"]=dict(revised_series={"eolica":8,"solar":8}, manifest_sha256=old.digest(MAN),
        note="Avaliação final em edição atualizada, não reprodução byte a byte da reserva original.")
    (D/"FINAL_RESULTADO_EDICAO03.json").write_text(json.dumps(rec,indent=2,ensure_ascii=False,allow_nan=False)+"\n")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=("auditar","verificar","executar"))
    p.add_argument("--workers",type=int,default=8)
    args=p.parse_args()
    if args.mode=="auditar":
        print(json.dumps(audit(),indent=2,ensure_ascii=False,allow_nan=False))
    elif args.mode=="verificar":
        z=edition_preflight()
        print(json.dumps(z,indent=2,ensure_ascii=False))
        if not z["allowed"]: raise SystemExit(2)
    else:
        prepare_and_run(args.workers)
if __name__=="__main__": main()

import json, sys, hashlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
from benchmark import fit,names
r=Path(__file__).resolve().parents[2]
e=r/"experiments"
sys.path[:0]=[str(e/"LEBRE-V0.52-PROTO-01"),str(e/"LEBRE-V0.56-DATA-01")]
import data_v052 as d
import dados_v056 as cl
cl._permitida = lambda family, ident: (family, ident) in cl.series("validacao2")
meter="chilledwater:Hog_office_Shawna"

def bdg_one():
    data=r/"bdgraw"
    v={}
    for k,h in (("chilledwater_cleaned","8211aaf210379af50cbf7af87579d12414c3500d3e3f4dea725761c93a172bcd"),("weather","94dc014ebaf1b67488c8321936ad76e22628ed2ca9f30dfdbeda911b64026484")):
        f=data/(k+".csv.real")
        with f.open("rb") as fd: assert hashlib.file_digest(fd,"sha256").hexdigest()==h
        v[k]=f
    kind,bid=meter.split(":")
    # Equivalente ao carregador original: só ler a coluna já diagnosticada.
    idx=pd.read_csv(v["chilledwater_cleaned"],nrows=0).columns[0]
    s=pd.read_csv(v["chilledwater_cleaned"],usecols=[idx,bid],index_col=0,parse_dates=True)[bid]
    w=pd.read_csv(v["weather"],parse_dates=["timestamp"])
    w=w[w.site_id==bid.split("_")[0]].drop_duplicates("timestamp",keep="first").set_index("timestamp").reindex(s.index)
    y=s.to_numpy(float,copy=True)
    y[y<0]=np.nan
    y=d._spike_filter(y,168)
    X,q=d._ffill_inputs(w[["airTemperature","dewTemperature"]].to_numpy(float))
    return X,y,q,dict(season=24,season2=168,reference="seasonal")

def job(task):
    fam,ident=task
    if fam=="bdg2":
        assert (fam,ident) in cl.series("validacao2")
        if sys.argv[1]=="bdg2":
            assert ident==meter
            X,y,q,k=bdg_one()
        else:
            s=d.load_bdg2(ident,final=True)
            X,y,q,k=s["X"],s["y"],s["quarantine"],dict(season=24,season2=168,reference="seasonal")
    else:
        assert (fam,ident) in cl.series("validacao2")
        s,k=cl.carregar(fam,ident)
        X,y,q,k=s["X"],s["y"],s["q"],dict(season=s["season"],season2=s["season2"],reference=k)
    start=int(.2*len(y))
    ok=np.isfinite(y); ok[:start]=False
    ret={}
    for m in names:
        f,c,e,s,met=fit(X,y,q,m,k,start=start)
        if m==names[0]: ref=(c,e,s)
        else: assert (c,e,s)==ref
        absolute=abs(f[ok]-y[ok])
        ret[m]=dict(**met,mae=float(absolute.mean()),mse=float((absolute**2).mean()),peak=float(absolute.max()),maxforecast=float(f[ok].max()))
    return dict(family=fam,series=ident,n=len(y),n_score=int(ok.sum()),maxy=float(np.nanmax(y)),metrics=ret)
if __name__=="__main__":
    fam=sys.argv[1]
    assert fam in ("bdg2","camels_cl","bdg2_all")
    if fam=="bdg2_all":
        f=Path(d.D)/"bdg2"/"building-data-genome-project-2-v1.0.zip"
        with f.open("rb") as fd:
            assert hashlib.file_digest(fd,"sha256").hexdigest()=="50ef5178c5d4ce18b0d0480140e83349d1b058f10b4b1e59b9e8698a7b8e417b"
    tasks=[("bdg2",meter)] if fam=="bdg2" else [(f,i) for f,i in cl.series("validacao2") if f==fam.removesuffix("_all")]
    with ProcessPoolExecutor(5) as ex:
        for row in ex.map(job,tasks): print(json.dumps(row,allow_nan=False),flush=True)

"""Only predefined comparisons and retrospective reference checks."""
from pathlib import Path
from statistics import median
import gzip,json,math
import numpy as np

P=Path(__file__).resolve().parent
V=("D4-clip","binary","half","graded")
def lines(p):
    if p.is_file():return p.read_text().splitlines()
    with gzip.open(str(p)+".gz","rt",encoding="utf-8") as f:return f.read().splitlines()
def read(f):return [json.loads(a) for a in lines(P/f)]
def geo(x): return math.exp(sum(map(math.log,x))/len(x))
def summary():
    s=read("sintetico.jsonl"); r=read("desenvolvimento.jsonl")
    assert len(s)==432 and len(r)==50
    assert len({(a["panel"],a["case"],a["seed"],a["scale"],a["zeros"],a["amplitude"]) for a in s})==432
    assert len({(a["family"],a["ident"]) for a in r})==50
    prev=P.parent/"LEBRE-V0.56-PROTO-04"
    ps={(a["case"],a["seed"],a["scale"]):a["metrics"] for a in map(json.loads,lines(prev/"sintetico.jsonl"))}
    pr={(a["family"],a["ident"]):a["metrics"] for a in map(json.loads,lines(prev/"desenvolvimento.jsonl"))}
    for x in s:
        if x["panel"]!="legacy": continue
        old=ps.pop((x["case"],x["seed"],x["scale"]))
        for n,m in (("D4-clip","D4-clip"),("binary","PROTO-04")):
            for z in ("peak","mae24"):
                assert math.isclose(old[m][z],x["metrics"][n][z],rel_tol=1e-10,abs_tol=1e-10)
    assert not ps
    for x in r:
        old=pr.pop((x["family"],x["ident"]))
        for n,m in (("D4-clip","D4-clip"),("binary","PROTO-04")):
            assert math.isclose(old[m]["mse"],x["metrics"][n]["mse"],rel_tol=1e-10,abs_tol=1e-10)
        assert math.isclose(old["v0.55"]["mse"],x["metrics"]["D4-clip"]["mse_v055"],rel_tol=1e-10,abs_tol=1e-10)
    assert not pr
    panels={}
    for panel in ("legacy","stress"):
        p=[a for a in s if a["panel"]==panel]
        assert len(p)==(240 if panel=="legacy" else 192)
        cat={}
        for c in dict.fromkeys(a["case"] for a in p):
            rows=[a["metrics"] for a in p if a["case"]==c]; cat[c]={}
            for n in V:
                d=[r[n] for r in rows]; stable=[x["recovery"] for x in d if x["recovery"] is not None]
                cat[c][n]=dict(n=len(d),mae_med=median(a["mae24"] for a in d),
                    peak_p95=float(np.quantile([a["peak"] for a in d],.95)),peak_max=max(a["peak"] for a in d),
                    recovery_med=median(stable) if stable else None,censored=len(d)-len(stable),
                    mae_improved=sum(x[n]["mae24"]<x["D4-clip"]["mae24"]-1e-10 for x in rows),
                    mae_worsened=sum(x[n]["mae24"]>x["D4-clip"]["mae24"]+1e-10 for x in rows))
        panels[panel]=cat
    real={}
    for f in ("camels_cl","bdg2"):
        a=[v for v in r if v["family"]==f];base=[z["metrics"] for z in a]
        assert len(a)==(20 if f=="camels_cl" else 30)
        real[f]={n:dict(n=len(a),mse_d4=geo([z[n]["mse"]/z["D4-clip"]["mse"] for z in base]),
                       mse_v55=geo([z[n]["mse"]/z[n]["mse_v055"] for z in base]),
                       peak=max([p["peak_ratio"] for z in base for p in z[n]["events"]],default=None),
                       events=sum(len(z[n]["events"]) for z in base),
                       exceed=sum(p["peak_ratio"]>1.5 for z in base for p in z[n]["events"]),
                       active=sum(z["active"] for z in a),cost_base=median(z[n]["cost_base"] for z in base))
                for n in V}
    tri={}
    for n in V[1:]:
        t={}
        for panel,cat in panels.items():
            a,b=cat["pulse"],cat["sustained"]
            t[panel]=dict(pulse_mae=a[n]["mae_med"]<=a["D4-clip"]["mae_med"],
              sustained_mae=b[n]["mae_med"]<=1.05*b["D4-clip"]["mae_med"],
              p95=all(c[n]["peak_p95"]<=1.10*c["D4-clip"]["peak_p95"] for c in (a,b)))
        t["real"]=dict(mse=all(d[n]["mse_d4"]<=1.02 for d in real.values()) and real["camels_cl"][n]["mse_v55"]<1.,
                       tail=real["bdg2"][n]["exceed"]==0)
        tri[n]={"gates":t,"passes":all(all(v.values()) for v in t.values())}
    return dict(panels=panels,real=real,triage=tri,verified_legacy=240,verified_real=50)
if __name__=="__main__": print(json.dumps(summary(),indent=2,ensure_ascii=False,allow_nan=False))

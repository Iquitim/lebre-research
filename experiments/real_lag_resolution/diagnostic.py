"""Equal-width grouped vs one resolved lag: exploratory offline diagnostic."""
import argparse
import csv
import hashlib
import io
import json
import warnings
from datetime import datetime, timedelta
from pathlib import Path
from zipfile import ZipFile

import numpy as np

BANDS = ((1, 1), (2, 2), (3, 4), (5, 8), (9, 16))
ETT = ("HUFL", "HULL", "MUFL", "MULL", "LUFL", "LULL")
BEIJING = ("TEMP", "PRES", "DEWP", "WSPM")


def number(s):
    return float(s) if s not in ("", "NA", "NaN") else np.nan


def parse(file, inputs, target, stamp):
    rows = sorted((stamp(row), [number(row[col]) for col in (target,*inputs)])
                  for row in csv.DictReader(file))
    dt = timedelta(hours=1)
    if not rows or any(b[0]-a[0]!=dt for a,b in zip(rows,rows[1:])):
        raise ValueError("Non-contiguous or duplicate timestamps; refuse index-based lags")
    values = np.asarray([r[1] for r in rows])
    times = [r[0].isoformat() for r in rows]
    return (values[:,1:],values[:,0],times)


def features(x,y):
    n,d = x.shape
    t = np.arange(16,n)
    ar = np.column_stack([y[t-1],y[t-2],
                          *(f(2*np.pi*t/period) for period in (24,168) for f in (np.sin,np.cos))])
    exact = np.stack([x[t-lag] for lag in range(1,17)],axis=2)
    means = np.stack([exact[:,:,a-1:b].mean(axis=2) for a,b in BANDS],axis=2)
    grouped = np.column_stack((ar,means.reshape(len(t),d*len(BANDS))))
    valid = np.isfinite(y[t]) & np.isfinite(ar).all(axis=1) & np.isfinite(exact).all(axis=(1,2))
    return t[valid], y[t][valid], ar[valid], grouped[valid], exact[valid]


def fit_predict(x,y,train,eval_):
    a,b = x[train],y[train]
    if len(a)<100:
        raise ValueError("Insufficient training rows")
    mu, sd = a.mean(axis=0), a.std(axis=0)
    sd = np.where(sd>1e-12,sd,1.)
    a = (a-mu)/sd
    ym = b.mean()
    w = np.linalg.solve(a.T@a + 0.001*len(a)*np.eye(a.shape[1]),a.T@(b-ym))
    return (x[eval_]-mu)/sd@w+ym


def select_lag(grouped,exact,y,train,val,ar_width):
    mae = lambda pred: float(np.mean(abs(pred-y[val])))
    best, choice = mae(fit_predict(grouped,y,train,val)), None
    variant = grouped.copy()
    for c in range(exact.shape[1]):
        for k,(a,b) in enumerate(BANDS):
            if a==b:
                continue
            i = ar_width + c*len(BANDS)+k
            for lag in range(a,b+1):
                variant[:,i]=exact[:,c,lag-1]
                err = mae(fit_predict(variant,y,train,val))
                if err<best:
                    best,choice=err,(c,k,lag)
            variant[:,i]=grouped[:,i]
    return choice


def evaluate(x,y,columns):
    n = len(y)
    t,z,ar,g,lag = features(x,y)
    a,b = int(.4*n),int(.6*n)
    fit,val,test = t<a,(a<=t)&(t<b),t>=b
    if min(fit.sum(),val.sum(),test.sum())<120:
        raise ValueError("Insufficient shared rows")
    choice = select_lag(g,lag,z,fit,val,ar.shape[1])
    base = fit_predict(g,z,~test,test)
    ar_pred = fit_predict(ar,z,~test,test)
    exact_pred = base
    label = None
    if choice is not None:
        c,k,j = choice
        g = g.copy()
        g[:,ar.shape[1]+c*len(BANDS)+k] = lag[:,c,j-1]
        exact_pred = fit_predict(g,z,~test,test)
        label = [columns[c],list(BANDS[k]),j]
    eb, ev, ea = (abs(p-z[test]) for p in (base,exact_pred,ar_pred))
    blocks = (t[test]-b)//168
    block_diff = [float(np.mean(ev[blocks==i]-eb[blocks==i]))
                  for i in np.unique(blocks) if (blocks==i).sum()>=120]
    return dict(choice=label,n=int(test.sum()),n_total=len(y),test_start_index=b,
                full_test_rows=len(y)-b, grouped_mae=float(eb.mean()),exact_mae=float(ev.mean()),
                ar_mae=float(ea.mean()),ratio=float(ev.mean()/max(eb.mean(),1e-8)),
                block_wins=sum(d<0 for d in block_diff),blocks=len(block_diff))


def control():
    rng = np.random.default_rng(721)
    x = rng.normal(size=(10000,1))
    eps = rng.normal(scale=.35,size=len(x))
    y = np.zeros(len(x))
    for t in range(7,len(y)):
        y[t] = .45*y[t-1]+.85*x[t-7,0]+eps[t]
    r = evaluate(x,y,("x",))
    assert r["choice"]==["x",[5,8],7] and r["ratio"]<=.9,r
    return r


def load(data):
    for name in ("ETTh1","ETTh2"):
        with (data/f"{name}.csv").open() as f:
            yield ("ETT",name,ETT,*parse(f,ETT,"OT",lambda r:datetime.fromisoformat(r["date"])))
    with ZipFile(data/"prsa.zip") as zipf:
        paths = sorted(p for p in zipf.namelist() if p.endswith(".csv"))
        assert len(paths)==12
        for p in paths:
            name = Path(p).name.split("_")[2]
            with io.TextIOWrapper(zipf.open(p),encoding="utf-8-sig") as f:
                yield ("Beijing",name,BEIJING,*parse(f,BEIJING,"PM2.5",lambda r:datetime(
                    *(int(r[k]) for k in ("year","month","day","hour")))))


def run(data):
    rows = [dict(domain=domain,series=name,test_start=times[int(.6*len(times))],
                 test_end=times[-1],**evaluate(x,y,columns))
            for domain,name,columns,x,y,times in load(data)]
    out = {}
    for d in ("ETT","Beijing"):
        g = [r for r in rows if r["domain"]==d]
        median,p90 = map(float,np.quantile([r["ratio"] for r in g],[.5,.9]))
        wins,blocks = (sum(r[k] for r in g) for k in ("block_wins","blocks"))
        out[d] = dict(median=median,p90=p90,block_wins=wins,blocks=blocks,
                      passes=bool(median<=.98 and p90<=1.02 and blocks>0 and 2*wins>=blocks))
    hashes = {p:hashlib.sha256((data/p).read_bytes()).hexdigest()
              for p in ("ETTh1.csv","ETTh2.csv","prsa.zip")}
    return dict(numpy=np.__version__, sources=hashes,rows=rows,domains=out)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data",type=Path,default=Path("data"))
    p.add_argument("--output",type=Path)
    p.add_argument("--smoke",action="store_true")
    args = p.parse_args()
    with warnings.catch_warnings():
        warnings.simplefilter("error", RuntimeWarning)
        report = {"positive_control":control()}
        if not args.smoke:
            report.update(run(args.data))
    txt = json.dumps(report,indent=2,allow_nan=False)+"\n"
    if args.output:
        args.output.write_text(txt)
    else:
        print(txt,end="")


if __name__ == "__main__":
    main()

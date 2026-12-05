"""Retrospective 2x2 memory cadence/representation contrast on the two cases."""
from copy import deepcopy
from collections import deque
from itertools import product
from trace05 import P, TARGETS, verify, bdg, make, point, update, snapshot
from lebre056.precision056 import DormantPrecisionParam,V055
from lebre056._precision import BANDS
import json

def run(task,t):
    ident,X,y,q,kw=task
    results={}
    for rep,rate in product(("v055","D4"),("fixed8","ondemand")):
        st=make(X.shape[1],kw)
        m=st[1]
        if rate=="fixed8":
            # V055 (canonical shapes) or D4 (shape changes), both with clipping.
            m._m1=DormantPrecisionParam(m.n_inputs,every=8,clip=True,ylags=2 if rep=="v055" else 3,nbands=5 if rep=="v055" else 3)
        elif rep=="v055":
            m._m1.K=2; m._m1.bands=BANDS[:5]; m._m1.yobs=deque(maxlen=2)
        for j in range(t):
            point(st,X[j]); update(st,y[j],q[j])
        point(st,X[t])
        S=deepcopy(st); n=m._m1.n_rls
        update(st,y[t],q[t])
        f=point(st,X[t])
        frozen=snapshot(m)
        did_update=m._m1.n_rls>n
        S[1]._m1._rls=lambda *a: None
        update(S,y[t],q[t])
        del S[1]._m1._rls
        blocked=point(S,X[t])
        results[rep+"/"+rate]=dict(out=f,raw=frozen["raw"],m1w=frozen["m1w"],
                                    rls_onset=did_update,blocked=blocked,blocked_raw=snapshot(S[1])["raw"])
    return dict(id=ident,t=t,truth=float(y[t+1]),results=results)

def main():
    verify()
    out=[run(t,TARGETS[t[0]]) for t in bdg(TARGETS)]
    (P/"factors.json").write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
if __name__=="__main__": main()

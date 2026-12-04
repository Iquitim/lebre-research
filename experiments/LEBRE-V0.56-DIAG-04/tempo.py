"""Microbenchmark exploratório sintético, após fixar as variantes. Medido sem instrumentação interna."""
import json, time, platform
import numpy as np
from benchmark import make, fit, names
def main():
    rng=np.random.default_rng(816)
    series=[make(c,822,1.) for c in ("zero","regime","stable")]
    rows=[]
    for k in range(8):
        for i in rng.permutation(len(names)):
            a=time.perf_counter_ns()
            for X,y,q in series:
                fit(X,y,q,names[i],{},detail=False)
            elapsed=(time.perf_counter_ns()-a)/3000/1000
            rows.append(dict(rep=k,variant=names[i],us_step=elapsed))
    print(json.dumps(dict(platform=platform.platform(),data=rows),indent=2))
if __name__=="__main__": main()

"""Explain the frozen synthetic baseline using read-only v0.55 replay traces."""
import argparse
import json
from pathlib import Path

import lebre
import numpy as np

from benchmark import EVENT, N, SEASON, SEEDS, RLS, generate, replay

SCENARIOS = ("stationary", "lag_switch", "sign_switch", "outlier", "noise_burst")
PERIODS = ((240,480), (480,504), (504,600), (600,960))
SNAPSHOTS = (479,480,504,600,959)


def loss(p, y, lo, hi):
    return float(np.mean(abs(p[lo:hi] - y[lo:hi])))


def first_crossing(p, y, threshold):
    err = abs(p[EVENT:600] - y[EVENT:600])
    roll = np.convolve(err, np.ones(SEASON) / SEASON, "valid")
    hits = np.flatnonzero(roll <= threshold)
    return int(hits[0] + SEASON - 1) if hits.size else None


def trace(scenario, seed):
    x, y = generate(scenario, seed)
    model = lebre.Lebre(n_inputs=2)
    out = np.empty((N, 5))
    snaps = {}
    timeline = []
    old = None
    for t,target in enumerate(y):
        # Same information contract as benchmark.py. All trace fields are
        # read after predict, before the target is revealed.
        row = x[t-1] if t else (0.,0.)
        f = model.predict(row)
        weights = model.layer_weights
        structure = tuple(model.structure)
        if structure != old:
            timeline.append((t,structure))
            old = structure
        m2_ref = ((1-weights["s"])*weights["h"][0] +
                  weights["s"]*weights["w"][0]) if model._R_def else 0.
        out[t] = f.value,model._L_core,model._L,weights["m1"],m2_ref
        if t in SNAPSHOTS:
            response = model.response("x0") if "x0" in structure else []
            snaps[t] = dict(accepted=structure,response=response,m1_inputs=weights["m1_inputs"],
                            m1=float(out[t,3]),m2_ref=float(m2_ref))
        model.observe(target)
    rls,_ = replay(RLS(False),x,y)
    core_only,_ = replay(lebre.Lebre(n_inputs=2, core_only=True),x,y)
    np.testing.assert_array_equal(out[:,1],core_only)
    if not np.isfinite(out).all():
        raise ArithmeticError("nonfinite trace")
    cols = dict(zip(("full","core","m1mix"),out[:,:3].T),rls=rls)
    threshold = 1.25 * loss(rls,y,240,480)
    active = np.repeat(["x0" in st for _,st in timeline],
                       np.diff([t for t,_ in timeline]+[N]))
    win = [dict(lo=a,hi=b,mae={k:loss(p,y,a,b) for k,p in cols.items()},
                x0_active_steps=int(active[a:b].sum()),
                m1=float(np.mean(out[a:b,3])),m2_ref=float(np.mean(out[a:b,4])))
           for a,b in PERIODS]
    return dict(scenario=scenario,seed=seed,windows=win,snapshots=snaps,
                structural_events=[vars(e) for e in model.events],
                structure_timeline=timeline,threshold=threshold,
                common_recovery={k:first_crossing(p,y,threshold) for k,p in cols.items()},
                signed_error={k:(p[EVENT:600]-y[EVENT:600]).tolist() for k,p in cols.items()})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--smoke",action="store_true")
    args = p.parse_args()
    seeds = list(SEEDS)[:1] if args.smoke else SEEDS
    rows = [trace(s,seed) for s in SCENARIOS for seed in seeds]
    args.output.write_text(json.dumps(rows,allow_nan=False,separators=(",",":"))+"\n")


if __name__ == "__main__":
    main()

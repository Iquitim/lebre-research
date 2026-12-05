"""Research-only correction exported as a patch; never edit the canonical package."""
import difflib, math, sys, warnings, json
from pathlib import Path
import numpy as np

P=Path(__file__).resolve().parent
SRC=P.parent/"LEBRE-V0.56-PROTO-02/lebre056"
HELPERS = '''def bounded_square(err, bound):
    a, b = abs(float(err)), float(bound)
    if not math.isfinite(a) or not math.isfinite(b) or b <= 0.0:
        # Invalid internal scales are not evidence that a challenger won.
        return 1.0
    if a >= b:
        return 1.0
    n, d = a*a, b*b
    return n/d if d > 0.0 and math.isfinite(d) and (n > 0.0 or a == 0.0) else (a/b)**2


def stable_screen_ratio(xy, xx, yy):
    # Preserve ordinary arithmetic; only recompute at nonrepresentable intermediates.
    xy, xx, yy = np.broadcast_arrays(xy, xx, yy)
    with np.errstate(over="ignore", under="ignore", invalid="ignore", divide="ignore"):
        n = xy ** 2
        d = xx * yy + 1e-12
        out = np.array(n / d, copy=True)
    bad = ~(np.isfinite(n) & np.isfinite(d) & np.isfinite(out) & (xx >= 0) & (yy >= 0))
    for index in zip(*np.nonzero(np.atleast_1d(bad))):
        i = index if out.ndim else ()
        a,b,c = float(xy[i]),float(xx[i]),float(yy[i])
        if not (math.isfinite(a) and math.isfinite(b) and math.isfinite(c) and b >= 0 and c >= 0):
            out[i] = 0.0
            continue
        root = math.hypot(math.sqrt(b)*math.sqrt(c), 1e-6)
        r = a/root
        r2 = r*r
        out[i] = r2 if math.isfinite(r2) else 0.0
    return out.item() if out.ndim == 0 else out


'''
def make_patch():
    core=(SRC/"_core.py").read_text()
    anchor=(SRC/"anchored.py").read_text()
    changes={
        "_core.py":(core,core.replace("POLES = ",HELPERS+"POLES = ",1)
           .replace("st[0] ** 2 / (st[1] * st[2] + 1e-12)", "stable_screen_ratio(*st)")
           .replace("self.sc_xy[:, i] ** 2 / (self.sc_xx[:, i] * self.sc_yy[i] + 1e-12)", "stable_screen_ratio(self.sc_xy[:, i], self.sc_xx[:, i], self.sc_yy[i])")
           .replace("self.sr_xy ** 2 / (self.sr_xx * self.sr_yy + 1e-12)", "stable_screen_ratio(self.sr_xy, self.sr_xx, self.sr_yy)")),
        "anchored.py":(anchor,anchor.replace("import math\n","import math\nfrom ._core import bounded_square\n",1)
           .replace("min(er * er / (B * B), 1.0)","bounded_square(er, B)")
           .replace("min((y - refs[j]) ** 2 / (B * B), 1.0)","bounded_square(y - refs[j], B)")
           .replace("min((y - g) ** 2 / (B * B), 1.0)","bounded_square(y - g, B)"))
    }
    return "".join("".join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),
                  fromfile=f"a/lebre056/{f}",tofile=f"b/lebre056/{f}")) for f,(a,b) in changes.items())

def replay(mode):
    # Supply module path as first entry before run04 imports lebre056.
    roots=sys.argv[2]
    sys.path.insert(0,roots)
    sys.path.insert(0,str(P.parent/"LEBRE-V0.56-VAL-04"))
    from run04 import bdg,make,point,update
    ids=["chilledwater:Eagle_food_Jennifer","chilledwater:Eagle_office_Yadira",
         "chilledwater:Eagle_office_Elias","chilledwater:Eagle_office_Norbert"]
    result={}
    for ident,X,y,q,kw in bdg(ids):
        S=make(X.shape[1],kw); out=[]
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter("always",RuntimeWarning)
            for x,z,b in zip(X,y,q):
                out.append(point(S,x));update(S,z,b)
        f=np.asarray(out)
        assert np.isfinite(f).all()
        result[ident]=dict(warnings=[dict(file=Path(w.filename).name,line=w.lineno,text=str(w.message)) for w in ws],
             mse=np.nanmean((f-y[:,None])**2,axis=0).tolist(),structures=[m.structure for m in S[:2]],
             structure_events=[[str(e) for e in m.events] for m in S[:2]])
        np.save(P/(mode+"_"+ident.replace(":","_")+".npy"),f)
    (P/(mode+".json")).write_text(json.dumps(result,indent=2)+"\n")

if __name__=="__main__":
    if sys.argv[1]=="patch":
        (P/"numeric.patch").write_text(make_patch())
    else:
        replay(sys.argv[1])

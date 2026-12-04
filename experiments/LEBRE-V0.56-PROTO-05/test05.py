from tempfile import TemporaryDirectory
from pathlib import Path
import math, unittest
import numpy as np

from run05 import make,construct,project,V
from graded import LebreGradedConfidence,RestartWeight,weighted_output

class ConfidenceTests(unittest.TestCase):
    def test_state_no_lookahead(self):
        g=RestartWeight()
        for _ in range(24):g.observe(0.)
        self.assertEqual(g.weight("graded"),1.)
        g.observe(100.)
        self.assertEqual(g.weight("graded"),.5)
        g.observe(0.)
        self.assertEqual(g.weight("graded"),.25)
        g.observe(None)
        self.assertEqual(g.weight("graded"),.25)
        g.observe(1.,True)
        self.assertEqual(g.weight("graded"),.25)
        g.observe(100.)
        self.assertEqual(g.weight("graded"),.5)
        g.observe(100.)
        self.assertEqual(g.weight("graded"),1.)
    def test_time_expires_even_if_target_missing(self):
        g=RestartWeight()
        for _ in range(24):g.observe(0.)
        g.observe(100.)
        for _ in range(24):g.observe(None)
        self.assertEqual(g.weight("graded"),1.)
    def test_projections_match_executable_models_and_states(self):
        X,y,q=make("pulse",12,1.)
        f,on,_=project(X,y,q,{})
        self.assertTrue(on.any())
        self.assertTrue(np.any(f[0]!=f[1]))
        a=construct("D4-clip",3,{})
        modes=["binary","half","graded"]
        run=[LebreGradedConfidence(3,policy=p) for p in modes]
        strict_binary=construct("PROTO-04",3,{})
        for j,(x,v,z) in enumerate(zip(X,y,q)):
            fa=a.predict(x)
            self.assertEqual(f[0,j],fa.value)
            self.assertEqual(f[1,j],strict_binary.predict(x).value)
            strict_binary.observe(v,z)
            for k,m in enumerate(run,1):
                got=m.predict(x)
                self.assertEqual(f[k,j],got.value)
                self.assertEqual(m._L,a._L)
                self.assertEqual(m._L_core,a._L_core)
                if math.isfinite(got.lower): self.assertAlmostEqual((got.lower+got.upper)/2,got.value)
                m.observe(v,z)
            a.observe(v,z)
        for m in run:
            np.testing.assert_array_equal(m._m1.w,a._m1.w)
            np.testing.assert_array_equal(m._m1.P,a._m1.P)
            np.testing.assert_array_equal(m._H.weights(),a._H.weights())
            np.testing.assert_array_equal(m._W.weights(),a._W.weights())
            self.assertEqual(m.core.events,a.core.events)
    def test_issue_only_after_seeing_positive(self):
        X,y,q=make("pulse",3,1.);z=y.copy();z[480:]=42.
        a=project(X,y,q,{})[0];b=project(X,z,q,{})[0]
        np.testing.assert_array_equal(a[:,:481],b[:,:481])
    def test_save_and_load_mid_guard(self):
        X,y,q=make("pulse",12,1.);m=LebreGradedConfidence(3)
        for x,v,a in zip(X[:481],y[:481],q[:481]):m.step(x,v,a)
        self.assertEqual(m.restart_weight.weight("graded"),.5)
        with TemporaryDirectory() as d:
            p=Path(d)/"state.pkl";m.save(p);n=LebreGradedConfidence.load(p)
            self.assertEqual(m.step(X[481],y[481]),n.step(X[481],y[481]))
if __name__=="__main__":unittest.main()

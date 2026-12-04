import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import numpy as np

from run_proto04 import construct, make, run_one
from prototype import RestartConfidence, LebreRestartConfidence

class GuardTests(unittest.TestCase):
    @staticmethod
    def zeros(n=24):
        g=RestartConfidence()
        for _ in range(n):g.observe(0.)
        return g
    def test_release_after_second_valid_positive(self):
        g=self.zeros()
        g.observe(1.)
        self.assertEqual(g.remaining,24)
        g.observe(2.)
        self.assertEqual(g.remaining,0)
    def test_exact_zero_and_quarantine_are_distinct(self):
        for bad in (math.nan,None,1e-10,-1.2):
            g=self.zeros(23);g.observe(bad);g.observe(1.)
            self.assertEqual(g.remaining,0,bad)
        g=self.zeros();g.observe(1.,True)
        self.assertEqual(g.remaining,0)
        g=self.zeros(23);g.observe(0.,True);g.observe(1.)
        self.assertEqual(g.remaining,0)
    def test_cap_counts_time_even_when_observations_missing(self):
        g=self.zeros();g.observe(1.)
        for _ in range(23): g.observe(None)
        self.assertEqual(g.remaining,1)
        g.observe(None);self.assertEqual(g.remaining,0)
    def test_pulse_can_never_change_prediction_before_seen(self):
        X,y,q=make("pulse",1,1.); z=y.copy();z[480:]=13
        a=run_one(X,y,q,"PROTO-04",{})[0];b=run_one(X,z,q,"PROTO-04",{})[0]
        np.testing.assert_array_equal(a[:481],b[:481])
    def test_point_learners_unchanged_interval_recents(self):
        X,y,q=make("pulse",12,1.)
        a,b=(construct(k,3,{}) for k in ("D4-clip","PROTO-04"))
        changed=0
        for t,(x,v,z) in enumerate(zip(X,y,q)):
            aa=a.predict(x);bb=b.predict(x)
            self.assertEqual(a._L_core,b._L_core)
            self.assertEqual(a._L,b._L)
            self.assertEqual(a._out,aa.value)
            self.assertEqual(b._out,bb.value)
            if bb.value!=aa.value:
                changed+=1
                self.assertTrue(b.shadow_used)
                self.assertAlmostEqual((bb.lower+bb.upper)/2,bb.value)
            a.observe(v,z);b.observe(v,z)
        self.assertGreater(changed,0)
        self.assertEqual(a.core.events,b.core.events)
        np.testing.assert_array_equal(a._m1.w,b._m1.w)
        np.testing.assert_array_equal(a._m1.P,b._m1.P)
        np.testing.assert_array_equal(a._H.weights(),b._H.weights())
        np.testing.assert_array_equal(a._W.weights(),b._W.weights())
        self.assertEqual(a._prod.s(),b._prod.s())
    def test_persistence_mid_guard(self):
        X,y,q=make("pulse",12,1.);m=LebreRestartConfidence(3)
        for x,v,z in zip(X[:481],y[:481],q[:481]):m.step(x,v,z)
        self.assertEqual(m.restart_confidence.remaining,24)
        with TemporaryDirectory() as d:
            p=Path(d)/"model.pkl";m.save(p);n=LebreRestartConfidence.load(p)
            self.assertEqual(n.restart_confidence,m.restart_confidence)
            self.assertEqual(m.step(X[481],y[481]),n.step(X[481],y[481]))

if __name__=="__main__":unittest.main()

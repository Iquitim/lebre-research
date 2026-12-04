"""Guard the simulation and cohort independence before evaluating new series."""
import unittest
import numpy as np
from run04 import auc,make,point,update,branch
from graded import LebreGradedConfidence
class Tests(unittest.TestCase):
    def sample(self):
        r=np.random.default_rng(907)
        X=r.normal(size=(240,2));y=30+X[:,0]*2;y[80:110]=0.;q=np.zeros(240,bool)
        return X,y,q
    def test_sustained_event_window_counts(self):
        _,y,q=self.sample()
        self.assertEqual(auc(y,q,0),([110],[110]))
        z=y.copy(); z[111:135]=0
        self.assertEqual(auc(z,q,0),([110,135],[135]))
    def test_shadow_matches_executable(self):
        X,y,q=self.sample();s=make(2,{})
        m=LebreGradedConfidence(2)
        for x,v,z in zip(X,y,q):
            self.assertEqual(point(s,x)[2],m.predict(x).value)
            update(s,v,z);m.observe(v,z)
        np.testing.assert_array_equal(s[1]._m1.w,m._m1.w)
    def test_branch_is_local_and_cannot_see_withheld_targets(self):
        X,y,q=self.sample();s=make(2,{})
        for t in range(111):point(s,X[t]);update(s,y[t],q[t])
        normal=branch(s,X,y,q,110)
        z=y.copy();z[112:114]+=600
        x=X.copy();x[111:115]+=100
        np.testing.assert_array_equal(normal,branch(s,x,z,q,110))
        self.assertTrue(np.isfinite(normal).all())
if __name__=="__main__":unittest.main()

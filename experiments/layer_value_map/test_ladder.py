import unittest
import numpy as np
from ladder import trace,record,rollup


class Tests(unittest.TestCase):
    def test_shadow_core_equals_package_trace(self):
        rng=np.random.default_rng(77)
        x=rng.normal(size=(600,2)); y=np.roll(x[:,0],2)
        p,c=trace(x,y,True)
        self.assertTrue(np.isfinite(p[300:]).all())
        self.assertGreater(c["full"],c["core_with_inputs"])

    def test_no_current_target_or_input(self):
        x=np.arange(500,dtype=float)[:,None]
        y=x[:,0].copy()
        p,_=trace(x,y)
        x[350:]+=1000;y[350:]*=-2
        q,_=trace(x,y)
        np.testing.assert_array_equal(p[:351],q[:351])

    def test_common_score_and_paired_direction(self):
        p=np.array([[2.,1.,1.,.5,.5],[0.,np.nan,0.,0.,0.],[4.,2.,2.,1.,1.]])
        d=record(p,np.zeros(3),np.arange(3),np.ones(3,dtype=bool))
        r=rollup(d)
        self.assertEqual(r["n"],2)
        self.assertEqual(r["edges"]["time_core"]["ci95"],[.5,.5])
        self.assertEqual(r["edges"]["input_core"]["classification"],"small_or_uncertain")


if __name__=="__main__":
    unittest.main()

import unittest
import numpy as np
from run import trace,synthetic,select,lossdiff,DEV,EVENT


class Tests(unittest.TestCase):
    def test_decision_applies_only_to_next_observation(self):
        d=np.ones(5)
        for k,p in (("ema",(.25,.18)),("cusum",(.02,.5))):
            m=select(d,np.ones(5,dtype=bool),k,p)
            np.testing.assert_array_equal(m,[False,True,True,True,True])

    def test_missing_target_not_used_to_update(self):
        for k,p in (("ema",(.25,.18)),("cusum",(.02,.5))):
            m=select([1.,1.,1.],[False,False,True],k,p)
            self.assertFalse(m.any())

    def test_shared_trace_does_not_see_current_target(self):
        x,y=synthetic("sign",DEV.start)
        z=y.copy()
        z[EVENT:]+=10
        a,_=trace(x[:EVENT+2],y[:EVENT+2])
        b,_=trace(x[:EVENT+2],z[:EVENT+2])
        np.testing.assert_array_equal(a[:EVENT+1],b[:EVENT+1])

    def test_audit_is_not_in_path_of_production_output(self):
        x,y=synthetic("arrival",DEV.start)
        a,_=trace(x,y)
        b,_=trace(x,y,True)
        np.testing.assert_array_equal(a,b)

    def test_loss_score_is_bounded_and_directional(self):
        p=np.array([[1.,0,0],[0,1.,0],[np.nan,1.,0]])
        d,b=lossdiff(p,np.zeros(3))
        self.assertGreater(d[0],0.99)
        self.assertLess(d[1],-0.99)
        self.assertFalse(b[2])


if __name__=="__main__":
    unittest.main()

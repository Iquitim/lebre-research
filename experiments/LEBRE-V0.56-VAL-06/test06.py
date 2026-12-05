import unittest
import numpy as np
from run06 import events,post,one,sum_scores

class Test06(unittest.TestCase):
    def test_action_starts_after_valid_onset(self):
        y=np.ones(240); q=np.zeros(240,bool); y[70:94]=0
        self.assertEqual(list(events(y,q,48)),[(94,True)])
        q[93]=True
        self.assertEqual(list(events(y,q,48)),[])
    def test_post_denominators_do_not_use_onset_or_mix_arms(self):
        e=np.zeros((3,24));e[0,1]=30;e[1,0]=60;e[2,2]=50
        d=post(e,20)
        self.assertEqual(d["hour1"]["den"],20)
        self.assertEqual(d["peak24"]["den"],30)
        self.assertEqual(d["hour1"]["ratio"],[0,3,0])
        self.assertEqual(d["steps"],[2,1,3])
    def test_end_to_end_and_fixed_denominator(self):
        x=np.random.default_rng(12).normal(size=(230,2));y=40+2*x[:,1]
        y[60:90]=0;q=np.zeros(len(y),bool)
        r=one(("gas:site_test",x,y,q,{}));self.assertEqual(len(r["events"]),1)
        e=r["events"][0]
        self.assertEqual(e["onset_abs"][1],e["onset_abs"][2])
        np.testing.assert_allclose(e["fixed_normal_anchor"]["peak24"],
             np.array(e["masked"]["peak24"]["abs"])/e["normal"]["peak24"]["den"])
        self.assertFalse(sum_scores([r])["coverage_pass"])

if __name__=="__main__":unittest.main()

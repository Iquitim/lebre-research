import unittest
import numpy as np
from run05 import strata,paired,tail,run_one
from test04 import Tests as Inherited04
class Tests05(unittest.TestCase):
    def test_prespecified_strata(self):
        y=np.ones(210); q=np.zeros(210,bool); y[20:44]=0; y[45:69]=0; y[100:124]=0; q[126]=True
        self.assertEqual(list(strata(y,q,0)),[(44,"pulse",False),(69,"sustained",False),(124,"other",True)])
        q[43]=True
        self.assertNotIn(44,[t for t,_,_ in strata(y,q,0)])
    def test_zero_denominator(self):
        a=paired([("a","s",{"mae":[1,0,0],"changed24":0})],"mae")
        self.assertIsNone(a["upper95"]);self.assertIsNone(a["ratio_D4"])
    def test_both_tails_and_pairing(self):
        a=[("a","s",dict(t=1,tail_D4=1.7,tail_grad=1.2,changed24=1,mae=[5,10,8]))]
        self.assertEqual(tail(a)["exceed_D4"],1);self.assertEqual(tail(a)["exceed_grad"],0)
        self.assertEqual(paired(a,"mae")["upper95"],.8)
    def test_end_to_end_small(self):
        rng=np.random.default_rng(1)
        X=rng.normal(size=(312,2)); y=4+np.abs(X[:,0]);q=np.zeros(len(y),bool);y[80:110]=0
        a=run_one(("steam:site_test",X,y,q,{}))
        self.assertGreater(a["n_pred"],0)
        self.assertEqual(a["events"][0]["kind"],"sustained")
        self.assertIn("mae6",a["events"][0]["masked"])

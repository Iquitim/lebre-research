import unittest

import numpy as np

from run import collapse, features, choose, summarize, CUT_TEST, GRID, hour_start


class Tests(unittest.TestCase):
    def test_conflicting_duplicate_discarded(self):
        val, conflict = collapse([0,None,0])
        self.assertEqual((val,conflict),(0,False))
        val, conflict = collapse([0,1])
        self.assertTrue(np.isnan(val))
        self.assertTrue(conflict)

    def test_midnight_convention_does_not_skip_or_overlap(self):
        self.assertEqual(hour_start("2026-02-01T01:00"),np.datetime64("2026-02-01T00"))
        self.assertEqual(hour_start("2026-01-31T23:59"),np.datetime64("2026-01-31T23"))
        with self.assertRaises(ValueError):
            hour_start("2026-01-31T17:59")

    def test_feature_time_order(self):
        x=np.arange(1000,dtype=float)
        t,y,ar,b,raw,p,d=features(x,x)
        np.testing.assert_equal(y,t)
        np.testing.assert_equal(ar[:,0],t-1)
        np.testing.assert_equal(raw[:,0],t-1)
        np.testing.assert_equal(raw[:,-1],t-16)
        np.testing.assert_equal(p[:,0],t-169)
        np.testing.assert_equal(d[:,0],t-3)
        np.testing.assert_equal(b[:,3],t-6.5)

    def test_injected_exact_lag(self):
        random=np.random.default_rng(3)
        x=random.normal(size=6000)
        y=np.roll(x,7)+random.normal(scale=.25,size=x.size)
        t,z,ar,group,exact,_,_=features(x,y)
        self.assertEqual(choose(ar,group,exact,z,t<3000,(3000<=t)&(t<4500)),(3,7))

    def test_common_bootstrap_pair(self):
        t=np.arange(500)+np.searchsorted(GRID,CUT_TEST)
        y=np.linspace(1,2,len(t))
        report=summarize(.9*y,y,t)
        np.testing.assert_allclose([report["ratio"],*report["ci95"]],.9)
        self.assertEqual(report["calendar_blocks"],3)


if __name__=="__main__":
    unittest.main()

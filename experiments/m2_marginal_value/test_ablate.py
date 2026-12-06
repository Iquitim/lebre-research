import unittest
from datetime import datetime,timedelta
import numpy as np
from ablate import errors,pack,reduction,segments


class AblationTests(unittest.TestCase):
    def test_keeps_three_model_errors_in_order(self):
        p=np.array([[0.,3.,1.,np.nan,np.nan],[8.,4.,2.,np.nan,np.nan]])
        y=np.array([2.,3.])
        np.testing.assert_equal(errors(p,y),[[2.,1.,1.],[5.,1.,1.]])
        self.assertEqual(pack(p,y,np.array([False,True]))["error_sums"],[5.,1.,1.])

    def test_paired_bootstrap(self):
        blocks=[{"n":100,"error_sums":[20.,10.,9.]},{"n":100,"error_sums":[50.,100.,90.]}]
        row=reduction(blocks,True)
        self.assertEqual(row["n"],200)
        np.testing.assert_allclose([row["ratio"],*row["ci95"]],.9)

    def test_gaps_not_joined(self):
        s=datetime(2017,1,1)
        rows=[(s+timedelta(minutes=t),[]) for t in (0,1,4,5,6)]
        self.assertEqual([len(x) for x in segments(rows)],[2,3])


if __name__=="__main__":
    unittest.main()

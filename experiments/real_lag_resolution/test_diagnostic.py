import io
import unittest
from datetime import datetime

import numpy as np

from diagnostic import control, evaluate, features, parse


class DiagnosticTests(unittest.TestCase):
    def test_positive_control(self):
        self.assertEqual(control()["choice"],["x",[5,8],7])

    def test_forecast_features_have_no_same_hour_inputs_or_target(self):
        x=np.arange(2500.,dtype=float)[:,None]
        y=np.arange(2500.,dtype=float)
        t,_,ar,g,raw=features(x,y)
        np.testing.assert_array_equal(raw[:,0,0],t-1)
        np.testing.assert_array_equal(raw[:,0,-1],t-16)
        np.testing.assert_array_equal(ar[:,0],t-1)
        np.testing.assert_array_equal(g[:,-1],t-12.5)

    def test_test_target_has_no_effect_on_lag_selection(self):
        rng=np.random.default_rng(32)
        x=rng.normal(size=(3000,1))
        y=np.roll(x[:,0],7)+rng.normal(scale=.1,size=len(x))
        z=y.copy()
        z[1800:] *= -10
        self.assertEqual(evaluate(x,y,("x",))["choice"],evaluate(x,z,("x",))["choice"])

    def test_skip_gaps_before_index_shifts(self):
        raw=io.StringIO("date,x,y\n2016-01-01 00:00:00,1,2\n2016-01-01 02:00:00,1,2\n")
        with self.assertRaisesRegex(ValueError,"Non-contiguous"):
            parse(raw,("x",),"y",lambda r:datetime.fromisoformat(r["date"]))


if __name__ == "__main__":
    unittest.main()

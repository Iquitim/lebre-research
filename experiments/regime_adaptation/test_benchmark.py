"""Quick invariants; run via python -m unittest test_benchmark."""
import unittest
import numpy as np
from lebre import Lebre

from benchmark import EVENT, N, SEASON, Persistence, RLS, generate, replay, scores


class BenchmarkTests(unittest.TestCase):
    def test_paired_scenarios_match_control_through_pre_event(self):
        x, y = generate("stationary", 1234)
        for name in ("lag_switch", "sign_switch", "outlier", "noise_burst"):
            u,v = generate(name, 1234)
            np.testing.assert_array_equal(x, u)
            np.testing.assert_array_equal(y[:EVENT], v[:EVENT])
            self.assertNotEqual(y[EVENT], v[EVENT])

    def test_forecast_is_invariant_to_current_and_future_observations(self):
        x, y = generate("stationary", 1234)
        xx, yy = x.copy(), y.copy()
        xx[EVENT:] += 5
        yy[EVENT:] += 1
        for make in (lambda: Lebre(n_inputs=2), lambda: RLS(False),
                     lambda: Persistence(1), lambda: Persistence(SEASON)):
            a,_ = replay(make(),x,y)
            b,_ = replay(make(),xx,yy)
            np.testing.assert_array_equal(a[:EVENT+1], b[:EVENT+1])

    def test_recovery_window_and_censor(self):
        e = np.ones(N)
        self.assertEqual(scores(e,1)["recovery"], SEASON-1)
        e[EVENT:600] = 2
        self.assertIsNone(scores(e,1)["recovery"])


if __name__ == "__main__":
    unittest.main()

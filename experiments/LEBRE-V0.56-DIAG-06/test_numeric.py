"""Smoke and stress checks against the patched research module."""
import numpy as np
from lebre056._core import bounded_square,stable_screen_ratio

def main():
    with np.errstate(all="raise"):
        assert bounded_square(1e200,1e-140)==1
        assert bounded_square(1e-220,2e-220)==.25
        assert bounded_square(1.,2.)==.25
        assert stable_screen_ratio(1e175,1e175,1e175)==1.
        assert stable_screen_ratio(float("inf"),1e175,1e175)==0.
        a=np.array([.1,3.,1e175]);b=np.array([1.,4.,1e175]);c=np.array([2.,5.,1e175])
        np.testing.assert_allclose(stable_screen_ratio(a,b,c),[.1**2/(2+1e-12),9/(20+1e-12),1.])
    print("Numeric smoke and stress checks passed.")
if __name__=="__main__":main()

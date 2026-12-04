"""Exercícios sintéticos e teste de bloqueio, sem acessar a reserva final."""
import unittest
from pathlib import Path
from unittest.mock import patch
import numpy as np

import run_adendo02 as m
from benchmark import fit

class Checks(unittest.TestCase):
    def test_models_match_validated_variants(self):
        rng=np.random.default_rng(912)
        X=rng.normal(size=(550,2))
        y=np.r_[np.zeros(250),10+X[250:,0]+rng.normal(size=300)]
        q=np.zeros(len(y),bool)
        s=dict(y=y,q=q,season=24,season2=168)
        for variant,name in (("A","v0.55"),("D4","D4-clip")):
            expected,*_=fit(X,y,q,name,dict(season=24,season2=168,reference="seasonal"))
            got,_=m.old.rodar(m.FrozenClip,s,"seasonal",X,variant)
            self.assertTrue(np.array_equal(expected,got),name)

    def test_tail_counts_and_uses_error_peak(self):
        y=np.r_[np.zeros(24),np.ones(26)]
        q=np.zeros(50,bool)
        a=np.ones(50)
        b=np.ones(50)
        b[26]=1.4
        events=m.restart(y,q,24,(a,b),.2)
        self.assertEqual(len(events),1)
        self.assertEqual(events[0]["step"],24)
        self.assertAlmostEqual(events[0]["ratio"],1.4)

    def test_incomplete_reserve_never_calls_loader(self):
        with patch.object(m,"preflight",return_value={"allowed":False}),patch.object(m,"setup") as setup:
            with self.assertRaises(SystemExit):
                m.execute(1)
            setup.assert_not_called()

if __name__=="__main__": unittest.main()

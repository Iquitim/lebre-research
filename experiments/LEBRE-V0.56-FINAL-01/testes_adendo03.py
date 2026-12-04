"""Infra tests; neither test instantiates a model on reserve data."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import pandas as pd

import run_adendo03 as m
class Checks(unittest.TestCase):
    def test_ons_projection_preserves_canonical_pivot(self):
        hours=m.dategrid("2026-09-01","2026-09-01")
        rows=pd.DataFrame({"din_instante":[str(hours[i]) for i in (0,0,1,1,2)],
            "nom_usina_conjunto":["one","one","two","out","two"],"val_geracaoverificada":[1.,3.,4.,99.,None],
            "campo_ignorado":["a"]*5})
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/"s.csv"; rows.to_csv(f,sep=";",index=False)
            f54=m.old.setup()._f54()
            expected=f54.geracao_ons([str(f)],hours)[["one","two"]]
            pd.testing.assert_frame_equal(expected,m.pivot_ons([f],{"one","two"},hours))
    def test_block_before_datasets(self):
        with patch.object(m,"edition_preflight",return_value={"allowed":False}),patch.object(m.old,"setup") as k:
            with self.assertRaises(SystemExit): m.prepare_and_run(1)
            k.assert_not_called()
if __name__=="__main__": unittest.main()

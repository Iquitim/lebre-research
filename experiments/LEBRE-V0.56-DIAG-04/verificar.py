import json
from leitura import linhas
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent
ref=json.loads((p.parent/"LEBRE-V0.56-VAL-02/VAL2_RESULTADO.json").read_text())
orig={(x['familia'],x['ident']):x['razao'] for x in ref['series']}
def read(file):
    return [json.loads(s) for s in linhas(p/file)]
assert len({(x['case'],x['seed'],x['scale']) for x in read('sintetico.jsonl')})==360
for file,n in [('bacias.jsonl',20),('medidor.jsonl',1),('predios.jsonl',30)]:
    vals=read(file)
    assert len({(x['family'],x['series']) for x in vals})==len(vals)==n
    for x in vals:
        historical=orig[x['family'],x['series']]
        m=x['metrics']
        assert np.isclose(m['D4']['mse']/m['v0.55']['mse'],historical,rtol=1e-8,atol=1e-10),x
    print(file,n,'séries, D4/A conferido contra o histórico')

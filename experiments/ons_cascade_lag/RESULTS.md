# Camargos → Itutinga: the upstream input did not pass the gate

The frozen stage 1 did not show a predictive advantage from adding grouped
Camargos flow to the same linear estimator. Therefore the exact-lag comparison
was not run. The LEBRE library and its published version remain unchanged.

The evaluation spans January–November 2026, with 7,882/8,016 hours (98.33%)
scoreable on the common mask. Models were fit on earlier observations.
All scores are paired and use the same one-hour forecast target.

| Model | MAE (m³/s) | Relative to own-history regression | Paired 95% ratio interval |
|---|---:|---:|---|
| Last Itutinga observation (persistence) | 1.8924 | −5.58% | Not calculated |
| Itutinga history (AR) | 2.0042 | Reference | — |
| AR + grouped prior Camargos values | 2.4724 | +23.36% | 1.024–1.474 |
| AR + Camargos with two hours extra latency | 2.0626 | +2.91% | 0.962–1.103 |
| AR + Camargos from seven days before | 2.0058 | +0.08% | 1.000–1.002 |

The deterioration is uneven. Camargos helped in 30 of 48 seven-day blocks,
but the losses outweighed the wins, particularly in March–May. April MAE rose
from 2.485 to 6.139 m³/s. The block intervals are descriptive for this one
cascade and do not resolve seasonal nonstationarity or measurement revisions.
Even the AR model is beaten by plain persistence; neither is evidence that
the hydraulic connection does not exist, or that the published LEBRE cannot
exploit it with another representation. Inflow accounting and operational
availability also cannot be inferred from archived hourly labels alone.

**Decision:** keep this cascade as a diagnostic, not as justification to
change M1. If pursuing upstream prediction, initially diagnose why the
high-error months dominate, verify measurement lineage/availability, and
include persistence as a mandatory comparator in a different preregistered
test. Avoid selecting a lag or deleting those months after seeing this split.

## Reproduce

Source: [ONS Dados Hidráulicos por Reservatório – base horária](https://dados.ons.org.br/dataset/dados_hidrologicos_ho).
This is the ONS hourly snapshot (subject to revision), not the verified daily
dataset. The original data are not committed. [result.json](result.json)
contains SHA-256 for each file, data audit, exact values and monthly diagnostics.

CPython 3.12.16; NumPy 2.3.5; PyArrow 21.0.0. From this directory:

```sh
mkdir -p data
for y in 2024 2025 2026; do
  for m in $(seq -w 1 12); do
    [ "$y-$m" = "2026-12" ] && continue
    f="DADOS_HIDROLOGICOS_HO_${y}_${m}.parquet"
    curl -fLsS "https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/dados_hidrologicos_ho/$f" -o "data/$f"
  done
done
python -m pip install numpy==2.3.5 pyarrow==21.0.0
OPENBLAS_NUM_THREADS=1 python -m unittest -v test_run
OPENBLAS_NUM_THREADS=1 python run.py --output replay.json
```

Five local tests passed, and two isolated replays produced identical JSON.

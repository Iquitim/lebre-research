# Real-data lag-resolution diagnostic

## Decision

Do not advance a LEBRE prototype on the strength of these data. Neither
domain met the precommitted 2% median gain requirement for replacing one
lag mean with an exact lag. The v0.55 architecture and 0.4.2 package were
not touched. This is an equal-width representation test with ridge, not
a head-to-head evaluation of an altered LEBRE.

| Domain | Series | Common test observations | Median exact/grouped MAE | p90 | Improved 7-day blocks | Gate |
|---|---:|---:|---:|---:|---:|---|
| ETT oil temperature | 2 | 13,936 | 1.001317 (+0.132%) | 1.002623 | 35/82 | Fail |
| Beijing PM2.5 | 12 | 160,689 | 0.999623 (−0.038%) | 1.000453 | 534/988 | Fail |

The positive control selected lag 7 inside band 5–8, as intended; MAE
fell from 0.6220 to 0.2759 (55.6%). This confirms the pipeline can detect
large information loss when a particular lag matters. The strongest real
case was Wanliu, with a 0.251% improvement. Every test result and selected
lag appears in [diagnostics.json](diagnostics.json).

## Why this result is limited

- On these targets and splits, the grouped exogenous model itself had a
  median MAE 0.275% higher than the no-exogenous AR control in ETT and
  1.122% higher in Beijing. Thus the tasks do not show a median advantage
  from the exogenous representation at all. The two experiments are not
  strong discriminators of lags in an exogenous-signal-rich domain.
- The 12 stations share weather and time; stations and weeks
  are not treated as IID evidence. p90 and block counts are descriptive.
- The calendar split evaluates one-step observed-data forecasting, not
  a causal physical lag, real change-point detection, or new-site transfer.
  No claims about performance during a particular event are made.
- A better next test would pick documented upstream/downstream systems
  with physically plausible transport delays, verify that upstream input
  adds measurable out-of-sample skill versus the no-input control, then
  repeat the equal-width test before changing M1. An ONS cascade can be
  exploratory; reserve different cascades or later windows for confirmation.

## Reproduce

CPython 3.12.16, NumPy 2.3.5, one BLAS thread. Run from this directory:

```sh
mkdir -p data
for i in 1 2; do
  curl -fLsS "https://raw.githubusercontent.com/zhouhaoyi/ETDataset/1d16c8f4f943005d613b5bc962e9eeb06058cf07/ETT-small/ETTh${i}.csv" -o "data/ETTh${i}.csv"
done
curl -fLsS 'https://archive.ics.uci.edu/static/public/501/beijing+multi+site+air+quality+data.zip' -o data/beijing.zip
unzip -p data/beijing.zip PRSA2017_Data_20130301-20170228.zip > data/prsa.zip
python -m pip install 'numpy==2.3.5'
OPENBLAS_NUM_THREADS=1 python -m unittest -v test_diagnostic
OPENBLAS_NUM_THREADS=1 python diagnostic.py --output replay.json
```

Four tests passed; two complete local replays produced byte-identical
JSON. File SHA-256 is recorded in the results to verify downloaded data.
No raw data is committed. Attribution: [ETDataset by Zhou et al.](https://github.com/zhouhaoyi/ETDataset)
and [Beijing Multi-Site Air Quality, Zhang et al., UCI 501 (CC BY 4.0)](https://doi.org/10.24432/C5RK5G).

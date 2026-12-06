# Shared-expert arbitration: diagnostic results

Python 3.12.16 / NumPy 2.3.5 / lebre 0.4.2.
Native audit disabled: package forecasts, intervals and shadow values exactly identical in the invariant replay.

Development selected: `{"name": "never", "param": [0.0, 0.0], "ratio": 1.0, "stable_switches": 0, "stable_n": 43200, "order": 12, "switch_rate": 0.0}` and `{"name": "never", "param": [0.0, 0.0], "ratio": 1.0, "stable_switches": 0, "stable_n": 43200, "order": 12, "switch_rate": 0.0}`.

| Policy | Median event ratio | Stable median | Stable p95 | Stable/nuisance switches per 1000 | Event with switch |
|---|---:|---:|---:|---:|---:|
| ref | 0.6768 | 2.3678 | 2.9371 | — | — |
| adaptive | 1.0000 | 1.0000 | 1.0974 | — | — |
| package | 1.0000 | 1.0000 | 1.0000 | — | — |
| audit | 1.0000 | 1.3595 | 1.6632 | 1.111 | 15/96 |
| ema | 0.6768 | 2.3678 | 2.9371 | 0.000 | 0/96 |
| cusum | 0.6768 | 2.3678 | 2.9371 | 0.000 | 0/96 |

All ratios are paired against production forecasts; lower is better.

| Case | Policy | Stable | Onset | +1–23 | +24–119 | +120–239 |
|---|---|---:|---:|---:|---:|---:|
| sign | audit | 1.502/1.666 | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 |
| sign | ema | 2.540/3.013 | 0.740/13.812 | 0.604/0.751 | 0.693/0.834 | 1.636/2.079 |
| sign | cusum | 2.540/3.013 | 0.740/13.812 | 0.604/0.751 | 0.693/0.834 | 1.636/2.079 |
| loss | audit | 1.502/1.666 | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 0.516/1.000 |
| loss | ema | 2.540/3.013 | 0.261/7.938 | 0.303/0.474 | 0.341/0.391 | 0.460/0.779 |
| loss | cusum | 2.540/3.013 | 0.261/7.938 | 0.303/0.474 | 0.341/0.391 | 0.460/0.779 |
| arrival | audit | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 1.004/1.077 | 1.125/1.393 |
| arrival | ema | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 1.004/1.077 | 1.125/1.393 |
| arrival | cusum | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 1.004/1.077 | 1.125/1.393 |
| stable_arx | audit | 1.502/1.666 | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 |
| stable_arx | ema | 2.540/3.013 | 5.159/320.124 | 2.522/3.836 | 2.684/3.386 | 2.869/3.335 |
| stable_arx | cusum | 2.540/3.013 | 5.159/320.124 | 2.522/3.836 | 2.684/3.386 | 2.869/3.335 |
| stable_walk | audit | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 |
| stable_walk | ema | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 |
| stable_walk | cusum | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 |
| outlier | audit | 1.502/1.666 | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 | 1.000/1.000 |
| outlier | ema | 2.540/3.013 | 0.944/1.290 | 2.777/4.089 | 2.695/3.385 | 2.869/3.333 |
| outlier | cusum | 2.540/3.013 | 0.944/1.290 | 2.777/4.089 | 2.695/3.385 | 2.869/3.333 |

Cells above are median / p95. One-step tail ratios can be unstable if reference errors are nearly zero.

## Measured holdout

SZVAV SHA-256: `512992155cb43c576a3ba1e45b37f20966f42c5b05980428fec8008bd054ee93`. MAE in °F. Identical common rows.

| Group | Scored / grid rows | Package | E-audit | EMA | CUSUM | REF | Adaptive |
|---|---:|---:|---:|---:|---:|---:|---:|
| fault | 4020/4320 | 0.1165 | 0.1384 | 0.2480 | 0.2480 | 0.2480 | 0.1175 |
| normal | 5759/5759 | 0.0322 | 0.0429 | 0.0652 | 0.0652 | 0.0652 | 0.0322 |
| onset_clock_first_two_hours | 120/120 | 0.2993 | 0.7312 | 0.8307 | 0.8307 | 0.8307 | 0.2993 |
| 2017-09-18 | 1140/1440 | 0.0602 | 0.0719 | 0.0719 | 0.0719 | 0.0719 | 0.0639 |
| 2017-09-19 | 1440/1440 | 0.0377 | 0.0539 | 0.0539 | 0.0539 | 0.0539 | 0.0377 |
| 2017-09-20 | 1440/1440 | 0.0249 | 0.0428 | 0.0428 | 0.0428 | 0.0428 | 0.0249 |
| 2017-09-21 | 1440/1440 | 0.0317 | 0.0565 | 0.0565 | 0.0565 | 0.0565 | 0.0317 |
| 2017-09-22 | 1440/1440 | 0.2398 | 0.2757 | 0.5817 | 0.5817 | 0.5817 | 0.2398 |
| 2017-09-23 | 1440/1440 | 0.0389 | 0.0389 | 0.0897 | 0.0897 | 0.0897 | 0.0389 |
| 2017-09-24 | 1439/1439 | 0.0332 | 0.0332 | 0.0718 | 0.0718 | 0.0718 | 0.0332 |
- normal hard switch counts: {'audit': 0, 'ema': 0, 'cusum': 0}.
- fault hard switch counts: {'audit': 1, 'ema': 0, 'cusum': 0}.
- onset_clock_first_two_hours hard switch counts: {'audit': 1, 'ema': 0, 'cusum': 0}.

This is a per-step paired comparison. One physical device is not an independent fleet. Do not interpret the day boundary as measured fault onset.
The selectors each keep one scalar accumulator and one mode bit; traces and output arrays are evaluation artifacts. Equal wall time, energy and MCU memory were not verified.

## Interpretation and decision

Do not replace production M2 with any hard policy tested here. The native
audit evaluated as a hard switch had median event MAE equal to the production
forecast, 35.95% more stable median error, and 1.111 stable/nuisance switches
per 1,000. The fixed test consists of 192 synthetic runs (96 true breaks),
separate from 72 calibration runs. Both simple selector families had some
grid points within the switch budget (EMA 2/12, CUSUM 4/12), but none beat
never switching on their calibration objective. Because both selected
fallback, their held-out scores are for **fixed reference**, not estimates
for all possible EMA/CUSUM configurations. Their lower aggregate median
event error masks much worse stable error and did not satisfy the gates.
A new choice based on the test scores would need separate validation.

On the measured SZVAV run from Berkeley Lab, the emitted forecast had
0.1165 °F MAE on labeled fault days, versus 0.1384 °F for audit-as-selector
(+18.9%) and 0.2480 °F for fixed reference. Through the first 120 minutes
of the date labeled as a new fault, audit-as-selector was worse than the
emitted forecast, but this is a clock-based window, not a detection-delay
estimate. Core+M1 alone was very close to the emitted output on this equipment
and does not warrant removing M2 without other evidence.

The research implication is to distinguish evidence used as an explanation
from evidence used to control forecasts. If continuing this line, preregister
a same-expert soft-mixer ablation on other equipment and use event regimes
where the two experts demonstrably disagree. Preserve the audit until its
diagnostic value has been assessed. This experiment did not test or overturn
the e-process used by the separate structural core, and did not measure
equivalent device cost.

## Reproduction

From this directory, with the pinned package and NumPy:

```sh
python -m pip install 'lebre==0.4.2' 'numpy==2.3.5'
curl -fLsS https://ndownloader.figshare.com/files/21403023 -o SZVAV.csv
OPENBLAS_NUM_THREADS=1 python -m unittest -v test_run
OPENBLAS_NUM_THREADS=1 python run.py --physical SZVAV.csv --output replay.json
python report.py replay.json
```

Five tests passed. Full generated JSON SHA-256:
`e98cccdabddbb1f6adb43cae7c2ceb2c8bde412a1850cd3ef0fe79e85df3d209`.
The machine-readable summary omits raw per-seed rows; regenerate them
with the script. No source dataset is committed.

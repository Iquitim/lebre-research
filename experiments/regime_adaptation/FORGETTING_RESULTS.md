# Exploratory triage: M1 forgetting

Candidate lambda=0.922744694428 per update; 69.0 observations of nominal half-life.
Same synthetic seeds already used for diagnosis. Only M1 forgetting changed.
Cells are median / p95 of paired candidate-to-unchanged MAE ratios.

| Scenario | Stable | +0–23 | +24–119 | +120–479 |
|---|---:|---:|---:|---:|
| stationary | 1.028 / 1.081 | 1.101 / 1.422 | 1.110 / 1.266 | 1.149 / 1.256 |
| seasonal | 1.036 / 1.089 | 1.042 / 1.473 | 1.057 / 1.294 | 1.107 / 1.186 |
| lag_switch | 1.028 / 1.081 | 1.037 / 1.158 | 0.998 / 1.087 | 0.993 / 1.111 |
| sign_switch | 1.028 / 1.081 | 1.025 / 1.138 | 0.916 / 1.001 | 0.733 / 1.072 |
| outlier | 1.028 / 1.081 | 1.049 / 1.286 | 1.101 / 1.273 | 1.151 / 1.259 |
| noise_burst | 1.028 / 1.081 | 1.050 / 1.239 | 1.269 / 1.580 | 1.145 / 1.249 |
| random_walk | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |

## Decision
- FAIL: both true changes, +24–119 median ≤0.90.
- FAIL: stability and nuisance medians ≤1.05.
- FAIL: all scenario-window p95 ≤1.25.

Do not advance this setting to independent validation.

## Interpretation and scope

The shorter memory helped when the relationship reversed sign: the
median paired error was 8.4% lower at +24–119 and 26.7% lower at +120–479.
It did essentially nothing for the lag switch (+24–119: 0.2% lower).
In the stationary control at +120–479, median error rose 14.9%. After
a noise burst, median error rose 26.9% over +24–119.
Consequently the shorter memory is not a safe general replacement.
There was no fresh validation because the exploratory gates rejected
this setting. The 0.4.2 public wheel remains unchanged.

A structural next question, not tested by this intervention: can the
model keep a precise lag cheaply without broadly expanding the input
dictionary? In the lag-switch generator the signal lag is one of four
independent Gaussian values averaged by M1. For an ideal population
predictor restricted to that mean (and other non-overlapping features)
the conditional variance of the signal input is 3/4, giving an
illustrative population MAE of about 0.650 after adding observation
noise, versus 0.279 for an oracle given the exact lag. This is not
a lower bound for the complete online LEBRE or for real series; it
explains why shortening memory cannot undo the representation loss
in this controlled setup. A distinct research cycle would first check
whether the limitation occurs with observed covariates and real data,
and freeze a cost ceiling before changing the representation.

Reproduce with `OPENBLAS_NUM_THREADS=1 python triage_forgetting.py`.
No installed files were edited. The temporary process-local override
is restored after each replay.

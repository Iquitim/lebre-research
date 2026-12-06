# Synthetic baseline results

Python 3.12.16, NumPy 2.3.5, LEBRE 0.4.2 (v0.55).
Paired synthetic diagnostics only; no candidate or independent evidence.

Each scenario has 32 paired seeds. For each window, cells give
median / p90 / p95 of LEBRE-to-comparator MAE ratios (lower is better).
Ratios use a floor of 1e-8 for the comparator MAE.

| Scenario | Comparator | Stable | Onset | +1–23 | +24–119 | +120–479 |
|---|---|---:|---:|---:|---:|---:|
| stationary | rls | 1.58/1.66/1.73 | 1.10/5.22/6.62 | 1.10/1.26/1.35 | 1.09/1.22/1.23 | 1.03/1.08/1.11 |
| stationary | last | 0.55/0.60/0.62 | 0.29/0.78/1.34 | 0.39/0.49/0.50 | 0.37/0.43/0.44 | 0.36/0.38/0.39 |
| stationary | seasonal24 | 0.40/0.46/0.47 | 0.53/1.26/1.94 | 0.28/0.34/0.35 | 0.27/0.31/0.33 | 0.26/0.29/0.29 |
| seasonal | rls | 1.63/1.82/1.84 | 1.56/6.24/16.03 | 1.29/1.60/1.83 | 1.35/1.54/1.56 | 1.28/1.38/1.39 |
| seasonal | last | 0.74/0.83/0.88 | 0.36/1.75/3.28 | 0.60/0.73/0.83 | 0.61/0.69/0.73 | 0.59/0.63/0.65 |
| seasonal | seasonal24 | 0.61/0.70/0.72 | 0.82/2.99/3.85 | 0.46/0.65/0.73 | 0.50/0.57/0.60 | 0.49/0.51/0.53 |
| lag_switch | rls | 1.58/1.66/1.73 | 1.03/1.65/1.97 | 1.09/1.22/1.27 | 1.61/1.80/1.84 | 2.42/2.79/2.93 |
| lag_switch | last | 0.55/0.60/0.62 | 1.37/3.59/3.83 | 1.18/1.48/1.61 | 1.16/1.31/1.33 | 0.91/0.99/1.01 |
| lag_switch | seasonal24 | 0.40/0.46/0.47 | 1.17/3.34/5.32 | 0.91/1.23/1.40 | 0.87/0.99/1.02 | 0.68/0.73/0.74 |
| sign_switch | rls | 1.58/1.66/1.73 | 1.00/1.20/2.93 | 1.08/1.22/1.27 | 1.36/1.53/1.58 | 2.15/2.41/2.49 |
| sign_switch | last | 0.55/0.60/0.62 | 2.81/10.65/14.58 | 1.66/1.94/1.95 | 1.34/1.47/1.50 | 0.85/0.93/0.93 |
| sign_switch | seasonal24 | 0.40/0.46/0.47 | 0.92/3.18/7.92 | 1.23/1.58/1.68 | 1.02/1.20/1.23 | 0.63/0.69/0.71 |
| outlier | rls | 1.58/1.66/1.73 | 1.00/1.04/1.06 | 0.95/1.17/1.35 | 1.01/1.12/1.17 | 1.03/1.08/1.10 |
| outlier | last | 0.55/0.60/0.62 | 0.93/1.31/1.36 | 0.37/0.47/0.53 | 0.37/0.43/0.43 | 0.36/0.38/0.39 |
| outlier | seasonal24 | 0.40/0.46/0.47 | 1.08/1.43/1.78 | 0.28/0.41/0.45 | 0.25/0.30/0.31 | 0.26/0.28/0.29 |
| noise_burst | rls | 1.58/1.66/1.73 | 1.00/1.84/2.48 | 0.99/1.11/1.13 | 1.02/1.25/1.29 | 1.05/1.16/1.22 |
| noise_burst | last | 0.55/0.60/0.62 | 0.67/2.65/4.94 | 0.79/0.86/0.94 | 0.39/0.45/0.49 | 0.37/0.41/0.42 |
| noise_burst | seasonal24 | 0.40/0.46/0.47 | 0.89/4.70/4.89 | 0.74/0.87/0.96 | 0.26/0.32/0.34 | 0.27/0.30/0.31 |
| random_walk | rls | 1.03/1.09/1.10 | 1.09/2.58/4.29 | 1.01/1.14/1.19 | 1.01/1.15/1.17 | 1.02/1.10/1.11 |
| random_walk | last | 0.92/1.00/1.00 | 0.92/5.73/28.51 | 0.92/1.03/1.16 | 0.91/1.00/1.01 | 0.92/1.00/1.00 |
| random_walk | seasonal24 | 0.69/0.73/0.75 | 0.75/3.41/6.54 | 0.72/1.02/1.10 | 0.68/0.76/0.78 | 0.69/0.74/0.76 |

## Recovery after true breaks

Not recovered by +119 is right-censored. Median step shown only when
at least half of the sample recovered; censored runs sort after +119.

| Scenario | Model | Recovered by +119 | Median step |
|---|---|---:|---:|
| lag_switch | lebre | 4/32 | not reached |
| lag_switch | rls | 11/32 | not reached |
| lag_switch | last | 32/32 | 23 |
| lag_switch | seasonal24 | 32/32 | 23 |
| sign_switch | lebre | 8/32 | not reached |
| sign_switch | rls | 2/32 | not reached |
| sign_switch | last | 32/32 | 23 |
| sign_switch | seasonal24 | 32/32 | 23 |

## Audit and runtime

Accepted non-gate structure events in +0–119 are diagnostic, not by
themselves false positives; stationary signals may be detected late.

| Scenario | Runs with acceptance in +0–119 | Runs adding an input at any step |
|---|---:|---:|
| stationary | 0/32 | 32/32 |
| seasonal | 2/32 | 32/32 |
| lag_switch | 0/32 | 17/32 |
| sign_switch | 0/32 | 17/32 |
| outlier | 0/32 | 32/32 |
| noise_burst | 0/32 | 32/32 |
| random_walk | 0/32 | 0/32 |

Median end-to-end wall time per step, one environment (includes Python loop; not an embedded benchmark):
- lebre: 236.3 µs
- rls: 14.2 µs
- last: 0.3 µs
- seasonal24: 0.3 µs

## Worst paired event-window cases versus RLS

Combined event windows +0–119 use absolute MAE, with each row representing a single seed.
- stationary, seed 2026120625: 1.25× (MAE 0.356 vs 0.284).
- seasonal, seed 2026120626: 1.73× (MAE 0.761 vs 0.441).
- lag_switch, seed 2026120609: 1.65× (MAE 1.160 vs 0.702).
- sign_switch, seed 2026120629: 1.48× (MAE 1.450 vs 0.981).
- outlier, seed 2026120602: 1.17× (MAE 0.400 vs 0.343).
- noise_burst, seed 2026120624: 1.19× (MAE 0.508 vs 0.428).
- random_walk, seed 2026120624: 1.18× (MAE 0.333 vs 0.283).

## Interpretation and next decision

In these correctly specified linear scenarios, RLS-ARX was given the lag
dictionary that contains the true model. The results do not estimate a general
win rate; they reveal a useful controlled failure mode. Median LEBRE MAE versus
RLS on +24–119 is 1.61× on a lag switch and 1.36× on a sign switch. The median
gap grows on +120–479. No accepted non-gate structural change was logged in
the first 120 affected steps of either break (64 runs); this does not establish
that the structure must change in a sign switch or that the cause is detection.
In the independent random-walk control neither distractor was added in the 32
runs. At a single step, tail ratios can be inflated by nearly zero comparator
error; multi-step windows and absolute errors are more interpretable.

The own-baseline recovery metric is a first crossing, not sustained recovery.
One may cross earlier simply because one's pre-event error was higher. Do not
use crossing counts to rank model skill. In the diagnostic stage, add a common
paired target and report uncensored error curves next to both recovery measures.

Next: replay the already-seen seeds with layer weights, accepted input and
response lag, evidence timeline, and signed forecast errors. Compare unchanged
LEBRE against core-only as an explanatory ablation, not a new candidate.
Check at least the median and worst lag/sign cases and corresponding controls.
Only prototype if a common mechanism survives this separation of structural
evidence from forecast error; later evidence must come from a new split.

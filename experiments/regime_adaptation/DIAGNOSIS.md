# Structural change diagnostic

Frozen synthetic seeds; exploratory, not independent validation.
Full, structural core, core+M1 output before M2, and RLS-ARX.
Core trace exactly equals a separate core-only replay on every step.

| Scenario | Steps | Full MAE | Core MAE | Core+M1 MAE | RLS MAE | Mean M1 weight¹ | Mean M2 reference weight¹ | x0 active¹ |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| stationary | 240–479 | 0.475 | 0.740 | 0.475 | 0.302 | 0.988 | 0.000 | 0.100 |
| stationary | 480–503 | 0.311 | 0.650 | 0.311 | 0.298 | 1.000 | 0.000 | 1.000 |
| stationary | 504–599 | 0.305 | 0.698 | 0.305 | 0.285 | 1.000 | 0.000 | 1.000 |
| stationary | 600–959 | 0.307 | 0.369 | 0.307 | 0.294 | 1.000 | 0.000 | 1.000 |
| lag_switch | 240–479 | 0.475 | 0.740 | 0.475 | 0.302 | 0.988 | 0.000 | 0.100 |
| lag_switch | 480–503 | 0.950 | 0.758 | 0.950 | 0.924 | 1.000 | 0.000 | 1.000 |
| lag_switch | 504–599 | 0.973 | 0.760 | 0.973 | 0.615 | 1.000 | 0.000 | 1.000 |
| lag_switch | 600–959 | 0.772 | 0.737 | 0.772 | 0.317 | 0.771 | 0.000 | 1.000 |
| sign_switch | 240–479 | 0.475 | 0.740 | 0.475 | 0.302 | 0.988 | 0.000 | 0.100 |
| sign_switch | 480–503 | 1.352 | 0.774 | 1.352 | 1.249 | 1.000 | 0.000 | 1.000 |
| sign_switch | 504–599 | 1.102 | 0.783 | 1.102 | 0.795 | 0.741 | 0.000 | 1.000 |
| sign_switch | 600–959 | 0.724 | 0.735 | 0.724 | 0.335 | 0.001 | 0.000 | 1.000 |
| outlier | 240–479 | 0.475 | 0.740 | 0.475 | 0.302 | 0.988 | 0.000 | 0.100 |
| outlier | 480–503 | 0.598 | 0.914 | 0.598 | 0.625 | 1.000 | 0.000 | 1.000 |
| outlier | 504–599 | 0.304 | 0.706 | 0.304 | 0.301 | 1.000 | 0.000 | 1.000 |
| outlier | 600–959 | 0.306 | 0.386 | 0.306 | 0.295 | 1.000 | 0.000 | 1.000 |
| noise_burst | 240–479 | 0.475 | 0.740 | 0.475 | 0.302 | 0.988 | 0.000 | 0.100 |
| noise_burst | 480–503 | 1.175 | 1.309 | 1.175 | 1.192 | 1.000 | 0.000 | 1.000 |
| noise_burst | 504–599 | 0.338 | 0.719 | 0.338 | 0.315 | 1.000 | 0.000 | 1.000 |
| noise_burst | 600–959 | 0.317 | 0.390 | 0.317 | 0.296 | 1.000 | 0.000 | 1.000 |

¹ Across seeds, median of each seed's window average.

| True break | x0 active at 480 | x0 active at 599's next forecast | Common recovery Full/Core/Core+M1/RLS |
|---|---:|---:|---|
| lag_switch | 17/32 | 17/32 | 0/0/0/11 of 32 |
| sign_switch | 17/32 | 17/32 | 0/0/0/2 of 32 |

Common recovery means the first 24-step rolling MAE below or equal to 1.25× the seed's pre-event RLS MAE by +119. Not sustained recovery.

## Event audit
- stationary, x0 tested (outcome logged), event timestamp 480–599: 0/32.
- stationary, x0 accepted, event timestamp 480–599: 0/32.
- stationary, any structural acceptance, event timestamp 480–599: 0/32.
- lag_switch, x0 tested (outcome logged), event timestamp 480–599: 0/32.
- lag_switch, x0 accepted, event timestamp 480–599: 0/32.
- lag_switch, any structural acceptance, event timestamp 480–599: 0/32.
- sign_switch, x0 tested (outcome logged), event timestamp 480–599: 0/32.
- sign_switch, x0 accepted, event timestamp 480–599: 0/32.
- sign_switch, any structural acceptance, event timestamp 480–599: 0/32.
- outlier, x0 tested (outcome logged), event timestamp 480–599: 0/32.
- outlier, x0 accepted, event timestamp 480–599: 0/32.
- outlier, any structural acceptance, event timestamp 480–599: 0/32.
- noise_burst, x0 tested (outcome logged), event timestamp 480–599: 0/32.
- noise_burst, x0 accepted, event timestamp 480–599: 0/32.
- noise_burst, any structural acceptance, event timestamp 480–599: 0/32.

## Layers and structure in extreme paired cases
- lag_switch, median-ranked seed 2026120601, full/RLS event MAE 1.448:
  - t=480, active [], x0 response [], M1 1.000, M2 ref 0.000
  - t=504, active [], x0 response [], M1 1.000, M2 ref 0.000
  - t=600, active [], x0 response [], M1 1.000, M2 ref 0.000
- lag_switch, worst seed 2026120609, full/RLS event MAE 1.653:
  - t=480, active ['x0'], x0 response [[[1, 1], 0.862427840946533], [[2, 3], 0.07191479263799198], [[4, 7], -0.010291248941227562], [[8, 15], -0.021663227473759584], [[16, 31], -0.00802012485254725]], M1 1.000, M2 ref 0.000
  - t=504, active ['x0'], x0 response [[[1, 1], 0.701689706921356], [[2, 3], 0.04189824922858977], [[4, 7], 0.01145602042659079], [[8, 15], -0.01891717705305701], [[16, 31], -0.008618830070165154]], M1 1.000, M2 ref 0.000
  - t=600, active ['x0'], x0 response [[[1, 1], 0.3611098267059664], [[2, 3], 0.08677013170615898], [[4, 7], 0.04565007164509509], [[8, 15], -0.01158357077807711], [[16, 31], -0.012388815783259455]], M1 1.000, M2 ref 0.000
- sign_switch, median-ranked seed 2026120622, full/RLS event MAE 1.300:
  - t=480, active [], x0 response [], M1 1.000, M2 ref 0.000
  - t=504, active [], x0 response [], M1 1.000, M2 ref 0.000
  - t=600, active [], x0 response [], M1 0.972, M2 ref 0.000
- sign_switch, worst seed 2026120629, full/RLS event MAE 1.479:
  - t=480, active ['x0'], x0 response [[[1, 1], 0.9248294787609503], [[2, 3], -0.00023323552186505728], [[4, 7], -0.010008978953526869], [[8, 15], -0.013784052163715905], [[16, 31], -0.006533914573754166]], M1 1.000, M2 ref 0.000
  - t=504, active ['x0'], x0 response [[[1, 1], 0.677426889466848], [[2, 3], -0.02434420309284623], [[4, 7], 0.0032494544433935907], [[8, 15], -0.017138189978914246], [[16, 31], -0.006179634697611951]], M1 1.000, M2 ref 0.000
  - t=600, active ['x0'], x0 response [[[1, 1], -0.14615061346083968], [[2, 3], 0.018952770876847796], [[4, 7], 0.0003726646036885721], [[8, 15], -0.014397963378921156], [[16, 31], -0.004532195379274522]], M1 0.073, M2 ref 0.000

## What this isolates

- M2 is effectively absent in these tested windows. Full and core+M1
  show the same median errors; the deterioration is already present
  before M2. Core-only predicts better immediately after both breaks
  but substantially worse at stability. Removing M1 is not a fix.
- The accepted input is present in the same 17/32 runs at the two
  snapshots. No structural acceptance is logged during either break.
  The event list records outcomes, not the state of every pending test.
  x0 standing active also says nothing about whether its lag and
  coefficient are right. The extreme cases show both absence of the
  correct input and an active input with a stale response.
- The M1 precision regression runs an update every 8 learned samples
  when awake and uses 0.999 forgetting per update. Nominal half-life
  is approximately 5,542 observations; this is not a measured lag
  or a guarantee. The benchmark RLS half-life is about 69 observations.
  In the lag-switch scenario, M1 also pools the new true input lag 7
  (from the supplied x[t−1]) with lags 4–6, unlike benchmark RLS.
  The sign switch does not require a lag dictionary change.
- The common-threshold check reproduces neither model's full long-run
  performance: the RLS threshold is deliberately stringent, and its
  own recovery is also low by step +119.

Reproduce with `python diagnose.py --output diagnosis.json` and
`python report_diagnosis.py diagnosis.json`. Forecast traces are collected
before observing each target. Private attributes are read only here and
pinned to the wheel in README. The generated traces stay out of Git.

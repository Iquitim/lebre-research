# Marginal value of M2: paired output ablation

Compare v0.55/0.4.2 emitted forecast against its own pre-M2 adaptive output
(core+M1) on the same hour/minute/step. Replay the unchanged package exactly
once; both forecasts are read before observing the target. The ablation
changes only the scored point output, not learning or state. This does not
test removal of code, calibration intervals, energy savings, or structural
e-processes. Reference-only is a contextual control.

## New replay, frozen before scoring

- Measured hardware: LBNL v3 experimental single-zone constant-air-volume AHU
  (SZCAV.csv, 21403020), and experimental multi-zone variable-air-volume AHU
  (MZVAV-2-1.csv, 21403011). Source and sensor units: inventory tables 2-1,
  3-2 at https://doi.org/10.6084/m9.figshare.11752740.v3. The previous
  SZVAV hardware stream and its result are not included. This is two devices
  from one publication, not independent evidence across providers.
- Predict supply air temperature. Inputs are last-observed outside temperature
  and supply-fan status if present in both schemas, otherwise only outside
  temperature. No labels used: diagnosis is measured forecasting, not fault
  detection or event timing. Normalize headers by trimming whitespace only.
  Sort timestamps, reject duplicates, split into intervals of exact 1-minute
  continuity. Keep all runs of at least 720 minutes. Restart model per run.
  First 300 minutes are warmup, not scored; no declared seasonal period.
  Keep missing values on their original timestamp, use common finite-output
  and target rows only. Use only t−1 input. Never fill from the future.
- Fresh synthetic seeds 2026123000–2026123023; 1200 steps per run and event
  index 600, first 300 excluded. The six frozen generator scenarios from the
  shared-expert benchmark are reused (stable ARX, stable walk, outlier, sign
  reversal, signal loss, signal arrival); new random draws are not new DGPs.
  Report stable and +0–119 from known synthetic changes separately.
- Measure paired per-device all-sample MAE as primary, the high-disagreement
  slice as secondary (|adaptive−reference| ≥ 0.5 °F measured; ≥ 0.35 target
  units synthetic), and exact/near-exact output activity (|M2−adaptive| >
  1e-9 target units). Report raw pooled ratios and per-day (hardware) or
  per-seed (synthetic) distributions. Mark any slice with fewer than 100
  scored observations insufficient. Disagreement is determined before
  observing target; also report active subset only descriptively.
- Resample day blocks for each measured device separately (2,000 draws,
  fixed seed 64130) for paired 95% ratio intervals; report day counts and
  possible dependence. Synthetic seeds compared paired within scenario.
  Practical threshold: at least 2% lower all-sample MAE per device with
  upper paired CI <1 for a clear across-device gain. Separately flag any
  scenario/day median degradation ≥2% or material p95 loss. A null or mixed
  result does not justify removing M2: the experiment does not test behavioral
  equivalence, interval effects or target-device costs.

No package changes, release, or merge. Record score counts, source hashes,
commands, failures and decision on this branch.

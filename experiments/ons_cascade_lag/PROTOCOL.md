# Camargos → Itutinga: out-of-time lag diagnostic

One known development cascade, not a blind independent basin. Use the ONS
hourly hydraulic snapshot, source https://dados.ons.org.br/dataset/dados_hidrologicos_ho.
Predict Itutinga inflow in m³/s from its own prior inflows; the optional signal
is Camargos outflow. Never use same-hour inputs or future values. ONS hour-end
timestamps are not proof of live measurement availability; the data can be revised
and inflow accounting may itself use upstream information. Report predictive
association, not travel time, causation or deployable real-time gain.

- Calendar split fixed before scores: 2024 fitting, 2025 selection, January–November
  2026 out-of-time scoring. Refit each fixed model on 2024–2025. Do not tune on 2026.
- Retain the exact hourly grid. Treat negative/missing measurements and conflicting
  duplicate timestamps as missing, collapse identical duplicates; no interpolation.
  Gate on at least 90% of test hours scoreable on common rows with all required lags.
  Record measured files, SHA-256, row counts and exact dates.
- One fixed standardized ridge estimator (squared loss + 0.001 slope penalty,
  unpenalized intercept). AR control has target lags 1,2,3,6,12,24,48,168 hours,
  plus day/week harmonic terms. Grouped ARX adds Camargos lag bands
  [1], [2], [3–4], [5–8], [9–16]. Report persistence as a sanity check.
- Controls: replace Camargos by its values seven days earlier as a seasonal placebo.
  Secondary availability test: assume Camargos takes two additional hours to arrive
  (shift all its bands by +2 hours). Primary comparisons and controls use the same
  observations. The placebo and delayed model do not determine the main criterion.
- Main stage 1: compare grouped ARX versus AR. Advance to exact-lag test only if
  primary MAE drops at least 2% and the upper limit of a paired 95% calendar-week
  block bootstrap MAE ratio is <1. Resample contiguous 168-hour blocks, 2,000 draws,
  seed 9142, ratio of total absolute error sums. Use 11 monthly MAEs and paired
  counts as diagnostics; do not treat individual hourly observations as IID.
- Stage 2 (conditional): choose one replacement of one multi-hour band with a lag
  inside that same band, selected solely on 2025 by validation MAE. No new parameter;
  break ties in favor of grouped then shorter lag in band enumeration order.
  Compare it versus grouped ARX on the exact same scored hours. Require 2% lower MAE
  and upper paired CI <1 before proposing a prototype. Either outcome is published.
- This is a representation diagnostic with a matched simple estimator, not a
  benchmark of a changed LEBRE or evidence to update the stable library.

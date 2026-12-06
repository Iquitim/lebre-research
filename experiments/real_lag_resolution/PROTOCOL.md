# Real-data diagnostic: does one exact lag help?

Status: exploratory mechanism check, frozen before scores. No modification to LEBRE.
The M1 family pools adjacent exogenous lags. Does keeping one exact lag rather
than its pooled band enable better real-series predictions at the same model size?

## Series and availability

- ETT-small upstream hourly ETTh1 and ETTh2 only: target OT; six load channels HUFL,
  HULL, MUFL, MULL, LUFL, LULL. The same transformers at finer sampling are not
  counted as replications. Source: https://github.com/zhouhaoyi/ETDataset.
- All 12 hourly Beijing Multi-Site Air Quality stations, UCI 501
  (https://doi.org/10.24432/C5RK5G): target PM2.5; inputs TEMP, PRES, DEWP, WSPM.
  Stations share regional weather and are not independent statistical replications.
- Sort and verify the hourly time grid, without shifting gaps; use only lags
  whose measurements precede the target. Exclude rows with any missing required
  lag or target, identically for all models. No test-target fitting or selection.
  This is an observed-data replay; source timestamps do not establish live latency.

## Equal-dimensional contrast

- Same one-step ridge estimator and numerical code for all representations.
  Shared features: y at lags 1 and 2 and sine/cosine of daily and weekly time;
  grouped model uses input bands [1], [2], [3–4], [5–8], [9–16] (M1 bands shifted
  by one step for causal covariate availability). Add a shared no-exogenous AR
  control with a smaller feature set for context, not the main contrast.
- Try the replacement of exactly one mean from a multi-lag band for one raw
  lag inside that band and same channel. No new fitted coefficients. Fit candidate
  and baseline ridge with standardized training features, unpenalized intercept,
  mean squared error plus 0.001 times squared slopes (same regularization).
- Fixed per-series chronological cuts by raw index 0–40% fit, 40–60% choose one
  replacement by lower validation MAE (otherwise retain grouped), then freeze choice,
  refit only on first 60%, and score on final 40%. Ties go to baseline, then candidate
  enumeration order. Report all selected lags, samples, ratios, median and p90 per
  domain, and count of contiguous seven-day test blocks with improved MAE
  (blocks with fewer than 120 common rows excluded). Do not tune on test.
- As a positive control, run same procedure on IID x with true lag 7, using
  y(t) = 0.45*y(t-1)+0.85*x(t-7)+Normal(0,0.35), fixed seed 721 and n=10000.
  Require finding x at lag 7 and at least 10% test improvement; otherwise
  invalidate all inferences until a bug is found and documented.
- Elevate to a LEBRE-specific prototype only if both domains individually
  show at least 2% median MAE gain, negative tails bounded at p90 ratio ≤1.02,
  and at least half of eligible blocks improve within each domain when
  pooling counts descriptively. If not, report size and heterogeneity,
  and do not generalize beyond these retrospective tasks. The diagnostic
  compares feature sets, not full online LEBRE, and does not establish a
  causal physical lag or true regime changes in the real series.

Do not commit source datasets. Record exact source references, SHA-256,
code, commands and results. If source retrieval fails, record availability
without substituting results from another task.

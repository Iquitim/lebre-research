# What earns its place in LEBRE v0.55?

Paired one-step forecasts, published 0.4.2, no changes to the package.
This is a layer-attribution diagnostic, not behavioral equivalence or a new release.

## Fixed ladder

1. Persistence (last observed target).
2. Time-only structural core: same configuration, all exogenous inputs withheld
   causally using zero-valued channels of the same width; retains own-history structure.
3. Structural core with real covariates, read from the full replay and independently
   checked against core-only. Compare to step 2 to isolate the gain from the structural
   core having covariates, not a guarantee about any inferred physical cause.
4. Adaptive mixture (core+M1) from the same full replay, before M2.
5. Published full output (M2). M2 audit mode is not the point forecast.

Each forecast precedes the same target and uses only data available by t−1.
Use a common finite forecast/target mask and exclude first 300 observations of
each run. No fitting on future labels, no threshold tuning. Reading trace fields
does not suppress learning in the full package. Config: public defaults, no
explicit season (reference is persistence).

## Data and measures

- Fresh draws, seeds 2026124000–2026124023, six previously frozen synthetic
  generators from shared_expert_arbitration. n=1200, true regime event t=600
  in sign reversal, signal loss and signal arrival. Report stable 300–599,
  transition 600–719, late 720–1199, and overall 300–1199. Outlier and
  stationary draw through same aligned windows, not interpreted as change.
- Reused measured equipment from the two preceding diagnostics: SZCAV,
  MZVAV-2-1 and SZVAV (LBNL v3, 21403020/21403011/21403023). Same common
  feature set for all: outside temperature and fan status. Target supply air
  temperature. Use all contiguous minute runs at least 720 long, warm up
  per run, no stitching across gaps. These known sensors/records are
  exploratory evidence, even when feature sets differ from prior analyses.
- Supplement with ONS Camargos outflow → Itutinga inflow on the same
  January–November 2026 file snapshot as ons_cascade_lag. Keep entire grid
  (do not compress missing hours), train online through the preceding years,
  score only January–November 2026. ONS archive availability is not proof
  of live availability. If snapshot cannot be accessed/replayed, report as
  unavailable without substituting another pair.
- For successive pairs report all common MAEs, pooled percentage change,
  paired median and p95 changes across seeds or time blocks, plus paired
  95% block bootstrap on ratios (2,000 draws, seed 91873; measured days,
  ONS 168-hour blocks, synthetic seeds), noting dependence. Classify a clear
  contribution only when pooled MAE improves by ≥2% and the upper CI bound
  is <1; flag harm when it worsens by ≥2% and the lower bound is >1. Otherwise
  label small/uncertain, not equivalent. Report tails and count where possible.
- Report exposed analytic FP cost per step for actual full/core-only pathways
  on representative runs. No separate M1-only cost claim from a shadow output.
  Do not infer CPU/energy gains from analytic counts. Record what publishes,
  what merits a separate study, and what remains unknown. Do not promote
  or delete modules based on this diagnostic.

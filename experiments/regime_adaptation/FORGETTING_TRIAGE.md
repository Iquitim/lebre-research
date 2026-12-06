# Exploratory M1 forgetting triage (frozen before execution)

The causal trace puts the immediate deterioration upstream of M2 and
repeatedly within the M1 mixture, without identifying a single cause.
Test only the longer memory mechanism. The candidate changes M1 RLS
forgetting from 0.999 per update to 0.99^8 per update (nominal per-step
forgetting equal to the existing RLS baseline when awake and updated
every eight steps). Leave cadence, lag bands, clip, structure, and
aggregation as is. Do not modify installed files or the stable repo.
This is one exploratory replay on already-seen seeds, not confirmation.

Stop this setting if any gate is missed:
- Candidate-to-v0.55 paired median MAE ratio ≤0.90 on both true changes,
  over steps +24–119.
- Every pre-event stability and every nuisance-control window has paired
  median ratio ≤1.05.
- All scenario-window p95 paired ratios ≤1.25.

If passed, freeze a separate fresh protocol before exposing any fresh
holdout; require preserved stability/tails, bounded runtime and absolute
performance against RLS-ARX. If the setting fails, report exactly why,
make no release or parameter sweep, and stop it. Different representation
changes are not covered by this parameter test.

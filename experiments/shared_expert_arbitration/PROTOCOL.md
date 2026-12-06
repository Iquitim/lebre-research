# Shared-expert arbitration diagnostic (v0.55)

## The code distinction that motivates the test

At v0.55 / lebre 0.4.2, the layer M2 e-process logs a REF↔LEBRE mode
through _review. The emitted value instead combines H and W using Prod.
The reported e-process mode is an audit, not a hard switch of the emitted
forecast. Capture both results separately, and verify the statement by
disabling gate review on a replay and checking identical forecast values and
intervals. Do not attribute production performance to the audit switches.

## Shared shadow comparison

- Replay published unchanged 0.4.2. For each time t extract the same past-only
  REF forecast and the same adaptive (core+M1) forecast already computed by
  the package, plus its actual emitted forecast. Shadow policies cannot affect
  their training, and see the target only after emitting their current forecast.
- Compare hard selectors initialized on REF: native audit mode; EMA of relative
  paired absolute-loss difference with hysteresis; and two-sided CUSUM **of
  paired loss difference**, not a reproduction of any particular paper's
  detector. Use fixed-REF and fixed-adaptive controls and the emitted package
  forecast separately. This does not isolate the structural core's decisions.
- EMA alpha {0.04,0.12,0.25}, switching thresholds {0.02,0.08,0.18,0.35}.
  CUSUM slack {0.02,0.08,0.18}, thresholds {1,3,6,12}. Positive relative
  loss favors adaptive. On reversal CUSUM accumulates only counterevidence
  to the current choice; after flip reset. Include never-switch fallback.
  Select one tuple per family on change-scenario dev median event MAE
  normalized by series-specific reference MAE on the same event window,
  constrained to at most one switch per 1,000 scored stable or nuisance
  observations. Ties prefer fewer stable/nuisance switches, then grid order.
- Synthetic split: 12 dev seeds 2026121000–2026121011; 32 test seeds
  2026122000–2026122031; 1,200 samples with event at 600 and warmup 300.
  Scenarios: stable ARX, stable random walk, ARX coefficient sign reversal,
  signal loss, signal arrival, isolated response outlier. Exogenous x observed
  only through t−1. Score +0, +1–23, +24–119, and +120–239, plus stable
  +300–599. Report common coverage, paired median and p95, stable/nuisance
  hard switch rate per 1,000 steps (operational proxy, not theoretical FAR),
  and first switch after event with failures counted. A switch is not
  automatically correct. Do not treat dominant mixer states as hard switches.
- A candidate justification requires at least 5% lower median paired MAE
  against the emitted package output on +0–119, no more than 2% worse stable
  median, p95 stable ratio ≤1.10, and stable/nuisance switches ≤1 per 1,000.
  Compare native audit mode to simple selectors under the same reporting
  metrics. This is a synthetic diagnostic, not demonstration of field value
  or a standalone guarantee. Report shadow-only time and memory limitations.

## Physical-data stage

The Berkeley Lab inventory (https://doi.org/10.6084/m9.figshare.11752740.v3)
contains separate runs and daily labels. Audit contiguous pre-change history,
timestamps, and agreement of labels and inventory before claiming physical
event delays. Do not concatenate isolated days to invent a transition.
A measured fault/free replay, if available, is a descriptive holdout with
fixed synthetic hyperparameters; only score change timing where independently
documented and contiguous. If the record fails the timing contract, report
that rather than score label-derived pseudo-events.

## Literature and boundary

See Shin, Ramdas & Rinaldo https://doi.org/10.51387/23-NEJSDS51 (false
alarms and delay are distinct, guarantees depend on null/model assumptions);
https://doi.org/10.1111/jtsa.12843 (forecast errors can drive change
monitoring); and DynaME https://doi.org/10.1145/3774904.3792731 (recurring vs
emergent drift). Our EMA and bounded-loss CUSUM are simple comparators, not
reproductions of these papers or statistically certified change detectors.
Stable package files, main and PyPI are not modified.

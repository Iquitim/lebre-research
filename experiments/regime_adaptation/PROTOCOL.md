# Regime adaptation: research protocol

Status: baseline diagnostic preregistered before running scored experiments. The stable library is not modified. This branch does not depend on the experimental v0.56 stack.

**Question.** When a predictive relationship changes, does LEBRE recover faster than simple alternatives without paying for it under stability or noise?

## Phase 1: establish the baseline

- Install and verify the published `lebre==0.4.2` (algorithm v0.55). Compare against seasonal persistence and online RLS-ARX. Include last-value persistence as a sanity check. All methods predict the same target one step ahead before seeing it; only observations through the previous step and identical covariate information are available.
- Use 32 reproducible seeds per synthetic scenario (2026120600–2026120631), length 960, warm-up 240, event at index 480. Include stationary control, recurring seasonal control, lag switch, coefficient sign switch, isolated response outlier, temporary noise burst, and independent random-walk distractor. Label true changes and nuisance controls separately. Declare generator equations and comparator settings in code. Keep these data for diagnosis, not confirmation.
- Score the first affected forecast, steps +1 through +23, and steps +24 through +119 separately. Compare stable loss over steps 240–479 and again after recovery. Use paired MAE and MAE scaled by the series' pre-event variability, with a documented denominator floor; report the median and 90th/95th percentiles across runs, with sample sizes and worst cases. Time to recovery: first 24-step rolling MAE at or below 1.25× the model's pre-event MAE (floor on the same scale), only after a full post-event window; report adaptation delay and recovery rate separately, with right-censoring at the horizon rather than silently dropping failures. Read structural activations from the library if exposed and report false changes separately from forecast error. Capture time per observation and describe measurement limitations.
- Compare matched splits and include continuous error curves and worst paired cases rather than infer success from average error. Any deviation from this protocol is versioned and explained; no tuning or retesting on a scored split counts as independent evidence.

## Phase 2: diagnose and, only if justified, prototype

Separate evidence arrival/detection delay, incorrect structure, and forecast error despite correct structure. Inspect known historical cases and synthetic replays on the diagnostic split. If one actionable mechanism recurs, document it and evaluate one isolated lever against unchanged v0.55. Otherwise stop prototype work and report the observed limits. Do not reopen the graded restart guard without new evidence.

## Phase 3: independent validation and decision

Before opening fresh data or running the candidate, freeze exact series IDs or generation/selection rules, baseline configurations, paired metrics, minimum effect, uncertainty method, and failure gates in a separate commit. Require a practically meaningful advantage on true change, no material penalty under stability or placebo, bounded tails, and measured cost compatible with the existing lightweight design. A test on fresh synthetic seeds remains synthetic; seek an independent historical source with documented regime boundaries and avoid reusing known series. Publish failures and non-results as well as gains. A green result is a recommendation, not an automatic merge into main or a PyPI release.

## Research record

Build → run → diagnose → preregister → confirm or stop. Track code, commands, exact dependencies, seed/series manifests, results, and decisions in this branch. No credentials, raw private data, or bulky datasets are committed. Classification, cybersecurity, and world modeling are outside this cycle.

# Reproduce the regime adaptation diagnostic

Use CPython 3.12 (tested with 3.12.16). From this directory:

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install 'numpy==2.3.5' 'lebre==0.4.2'
python -m unittest -v test_benchmark
OPENBLAS_NUM_THREADS=1 python benchmark.py --output baseline.json
python summarize.py baseline.json > replay.md
```

The LEBRE wheel used here has SHA-256
`bba1e485c38d53506ff80efea3b9b8bd4ab2db4331332db57566f2de7eaafa83`.
See [protocol](PROTOCOL.md) and [results](RESULTS.md). Seed and scenario
manifests are in the script; raw JSON is generated, not committed. JSON
includes per-step absolute errors through +119, both raw and pre-event-SD
scaled window summaries, timing, and accepted non-gate events. Timings vary
with host and are not used to check determinism. The stationary generator,
lag/sign changes, outlier and noise burst share random draws per seed. The
second input has no effect on the generator. The random-walk control uses two
unrelated integrated covariates and an AR(1) target without exogenous signal.

The event starts at step 480 (zero-based), +0 is the first affected target,
and forecasts receive only covariates at t−1 or earlier. Do not retune these
results as if they were a holdout. The next phase is a diagnosis, not a stable
package change.

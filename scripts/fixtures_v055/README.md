# Synthetic v0.55 reproduction fixtures

Copied without changes from [the `lebre` package's existing regression fixtures][source]
(commit `36b74a7deeda0cfd5b28c7c704379248ee1ff168`, Apache-2.0).
The original [fixture generator][generator] runs the frozen v0.55 research prototype B10
(commit `b0522a0`) on synthetic inputs (seeds 5591 and 5592).
These two self-contained cases exercise an integrated target driven by an input
and an unrelated random walk with wandering decoys, respectively. The `.npz`
files contain inputs, observations, quarantine flags, forecasts and interval bounds;
the paired JSON files contain metadata and expected structural decisions.
They are not data from any validation or final reserve.

`SHA256SUMS` records the copied bytes; the smoke test never regenerates or updates them.
Changing a reference is a separate, reviewable operation.

[source]: https://github.com/Iquitim/lebre/tree/36b74a7deeda0cfd5b28c7c704379248ee1ff168/tests/fixtures_v055
[generator]: https://github.com/Iquitim/lebre/blob/36b74a7deeda0cfd5b28c7c704379248ee1ff168/dev/make_fixtures_v055.py

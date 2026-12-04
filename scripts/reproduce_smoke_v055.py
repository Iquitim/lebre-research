#!/usr/bin/env python3
"""Replay two published synthetic v0.55 B10 fixtures; no data downloads or reserve access."""
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "scripts" / "fixtures_v055"
PROTO = ROOT / "experiments" / "LEBRE-V0.55-PROTO-01"
CASES = ("integrated_with_input", "random_walk_wandering_inputs")
LEVERS = (
    "REF_SPLIT", "INNOV", "SCREEN_CORE_INT", "INN_FROM_OWN_RESIDUAL",
    "PRED_FLOOR", "DIFF_FLOOR", "ANCHOR", "SLOW", "REF_CORE", "GATE_INTERNAL",
)


def require(condition, message):
    """Fail even if Python is run with optimizations."""
    if not condition:
        raise ValueError(message)


def verify_fixtures():
    manifest = {}
    for line in (FIXTURES / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = line.split()
        require(name not in manifest, f"duplicate fixture in manifest: {name}")
        manifest[name] = digest
    require(set(manifest) == {f"{case}.{ext}" for case in CASES for ext in ("npz", "json")},
            "fixture manifest does not list exactly the expected cases")
    for name, expected in manifest.items():
        actual = hashlib.sha256((FIXTURES / name).read_bytes()).hexdigest()
        require(actual == expected, f"SHA-256 mismatch: {name}")


def verify_forecast(actual, expected, name):
    require(actual.shape == expected.shape, f"{name}: shape mismatch")
    require(not np.isinf(expected).any(), f"{name}: unexpected infinity in reference")
    require(np.array_equal(np.isnan(actual), np.isnan(expected)), f"{name}: NaN mask mismatch")
    finite = np.isfinite(expected)
    require(finite.any() and np.isfinite(actual[finite]).all(), f"{name}: non-finite or empty forecast")
    # Same absolute scale tolerance as the published package regression.
    np.testing.assert_allclose(actual[finite], expected[finite], rtol=0,
                               atol=1e-9 * np.max(np.abs(expected[finite])), err_msg=name)


def replay(name, model_type, config, levers):
    meta = json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))
    with np.load(FIXTURES / f"{name}.npz", allow_pickle=False) as data:
        x, y, q = (data[key] for key in ("X", "y", "q"))
        require(meta["inputs"] == "here", f"{name}: fixture inputs must be self-contained")
        require(x.ndim == 2 and y.shape == q.shape == (len(x),), f"{name}: inconsistent input shapes")
        model = model_type(x.shape[1], season=meta["season"], season2=meta["season2"],
                           reference=meta["reference"], **config)
        core = model.core._core
        require({key: getattr(core, key) for key in LEVERS} == levers, "B10 levers differ from canonical config")
        output = np.empty((len(y), 3))
        equivalent_reports = meta["equivalents"] or {}
        equivalents = {}

        def report():
            return {unit: model.equivalent_inputs(unit) for unit in
                    [*(f"x{i}" for i in range(x.shape[1])), "own_past"]}

        for t, (row, target, quarantine) in enumerate(zip(x, y, q, strict=True), start=1):
            fc = model.step(row, float(target) if np.isfinite(target) else None,
                            quarantine=bool(quarantine))
            output[t - 1] = [fc.value, fc.lower, fc.upper]
            if str(t) in equivalent_reports:
                equivalents[str(t)] = report()
        if "end" in equivalent_reports:
            equivalents["end"] = report()
        for values, key in zip(output.T, ("forecast", "lower", "upper"), strict=True):
            verify_forecast(values, data[key], f"{name}/{key}")

    events = [(e.t, e.outcome, e.change, e.samples) for e in model.events]
    expected = [(t, o, c, n) for t, o, c, _, n in meta["events"]]
    require(events == expected, f"{name}: structural event sequence differs")
    np.testing.assert_allclose(
        [np.nan if e.log_evidence is None else e.log_evidence for e in model.events],
        [np.nan if le is None else le for _, _, _, le, _ in meta["events"]],
        rtol=0, atol=0.011, equal_nan=True, err_msg=f"{name}: event evidence differs")
    require(model.structure == meta["structure"], f"{name}: different final structure")
    external = [unit for unit in model.structure if unit.startswith("x")]
    require(external == (["x0"] if name == "integrated_with_input" else []),
            f"{name}: expected input/decoy control failed")
    require(equivalents == equivalent_reports, f"{name}: different equivalence reports")
    require(model.coverage == meta["coverage"], f"{name}: different interval coverage")
    require({key: model.m1_state[key] for key in meta["dormancy"]} == meta["dormancy"], f"{name}: different dormancy state")
    require(core.n_acc_rem == meta["triggered_removals"], f"{name}: different removal count")
    for key, value in (("m1_weight", model.layer_weights["m1"]), ("wS", core.wS), ("wI", core.wI)):
        require(math.isclose(value, meta[key], rel_tol=0, abs_tol=1e-9), f"{name}: {key} differs")
    require(math.isclose(model.cost_per_step, meta["cost_per_step"], rel_tol=1e-12),
            f"{name}: different analytic cost")
    print(f"[PASS] {name}: {len(y)} steps, {len(events)} events, structure {model.structure}")


def main():
    verify_fixtures()
    canonical = json.loads((ROOT / "configs" / "lebre_v055_canonical.json").read_text(encoding="utf-8"))
    require(canonical["model_class"] == "lebre055.model055.Lebre055"
            and canonical["config"] == {"variant": "B10"}, "unexpected canonical v0.55 model configuration")
    sys.path.insert(0, str(PROTO))
    from lebre055.model055 import Lebre055
    for case in CASES:
        replay(case, Lebre055, canonical["config"], canonical["variant_B10_levers"])
    print("RESULT: PASS (synthetic v0.55 smoke only; not the final evaluation)")


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, OSError, ValueError, TypeError, AttributeError, KeyError) as error:
        sys.exit(f"RESULT: FAIL ({error})")

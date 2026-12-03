import math
from pathlib import Path
import sys

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HERE), str(HERE.parent / "LEBRE-V0.56-PROTO-02")]
from lebre056.model056d import Lebre056D
from m1guard import Lebre056Guarded, CLIP_K, TARGET_LAG_LIMIT


def series(flat=0.0):
    rng = np.random.default_rng(0)
    X = rng.normal(size=(1600, 2))
    y = np.full(len(X), flat)
    y[400:] = 40 + 10 * X[400:, 0] + rng.normal(size=len(X) - 400)
    return X, y


def run(model, X, y, cut=None):
    logs = []
    for i, (x, yt) in enumerate(zip(X, y), start=cut or 0):
        f = model.predict(x).value
        q = model._m1
        lag = 0.0 if q.z is None else max(abs(q.z[1:4]))
        delta = 0.0 if q.e is None else abs(q.e - model._L_core)
        B = CLIP_K * max(math.sqrt(q.e2_core or 0.0), q._floor)
        logs.append((f, model._L_core, lag, delta, B, q.sdy or 0.0))
        model.observe(yt)
    return np.asarray(logs)


@pytest.mark.parametrize("flat", [0.0, 1e-10])
def test_zero_or_near_zero_then_resume(flat):
    X, y = series(flat)
    old, new = Lebre056D(2), Lebre056Guarded(2)
    legacy, repaired = run(old, X, y), run(new, X, y)
    assert max(legacy[:, 2]) > 1e12
    assert (legacy[:, 3] > legacy[:, 4] + 1e-9).any()
    assert np.isfinite(repaired).all()
    assert max(repaired[:, 2]) <= TARGET_LAG_LIMIT + 1e-12
    assert (repaired[:, 3] <= repaired[:, 4] + 1e-12).all()
    assert new._m1.rebases == 1
    # O choque pode acionar a quarentena automática do núcleo: ainda assim,
    # aprende uma nova escala depois que os alvos voltam a ser elegíveis.
    assert repaired[400, 5] < 1e-9
    assert repaired[-1, 5] > 1
    assert new._m1.n_rls > 0 and new._m1.ag.n > 0
    assert np.array_equal(legacy[:, 1], repaired[:, 1])
    assert old.core.events == new.core.events and old.structure == new.structure


def test_prequential_prefix_identical_at_first_different_target():
    X, y = series()
    other_y = y.copy()
    other_y[400:] = 0
    a = run(Lebre056Guarded(2), X[:420], y[:420])
    b = run(Lebre056Guarded(2), X[:420], other_y[:420])
    assert np.array_equal(a[:401], b[:401])
    assert not np.array_equal(a[401:], b[401:])


def test_persistent_state_and_step_api(tmp_path):
    X, y = series()
    m = Lebre056Guarded(2)
    for cut, (x, yt) in enumerate(zip(X, y), start=1):
        m.step(x, yt)
        if len(m._m1.scale_breaches) == 2:
            break
    else:
        pytest.fail("expected a checkpoint with two eligible post-transition targets")
    save = tmp_path / "model.pkl"
    m.save(save)
    restored = Lebre056Guarded.load(save)
    assert isinstance(restored, Lebre056Guarded)
    assert np.array_equal(run(m, X[cut:cut + 80], y[cut:cut + 80]), run(restored, X[cut:cut + 80], y[cut:cut + 80]))
    assert m._m1.rebases == restored._m1.rebases == 1


def test_quarantine_does_not_rebase():
    X, y = series()
    model = Lebre056Guarded(2)
    for x, yt in zip(X[:400], y[:400]):
        model.step(x, yt)
    for x, yt in zip(X[400:420], y[400:420]):
        model.step(x, yt, quarantine=True)
    assert model._m1.rebases == 0
    assert not model._m1.scale_breaches


def test_isolated_spike_does_not_rebase():
    X, y = series()
    y[401:420] = 0
    model = Lebre056Guarded(2)
    run(model, X[:420], y[:420])
    assert model._m1.rebases == 0


def test_dormant_scale_guard_resets_wake_evidence():
    X, y = series()
    model = Lebre056Guarded(2)
    run(model, X[:400], y[:400])
    q = model._m1
    q.dormant = True
    q.ema_g, q.ema_s, q.n_samples = 5.0, 10.0, 1
    # Exercita o M1 isolado com três alvos explicitamente elegíveis,
    # sem depender da duração da quarentena automática do núcleo.
    for seen, (x, yt) in enumerate(zip(X[400:403], y[400:403]), start=1):
        q.predict(x, 0.0)
        assert q.rebases == 0  # ainda não observou o alvo deste passo
        q.observe(yt, 0.0, learn=True, floor=0.0)
        assert q.rebases == (seen == 3)
    assert q.dormant and q.rebases == 1
    assert q.n_samples == 0 and q.ema_g is None and q.ema_s is None
    assert q.n_rls == 0 and q.ag.n == 0


def test_core_only_matches_frozen_d4():
    X, y = series()
    a, b = Lebre056D(2, core_only=True), Lebre056Guarded(2, core_only=True)
    assert [a.step(x, yt) for x, yt in zip(X, y)] == [b.step(x, yt) for x, yt in zip(X, y)]


def test_relative_floor_for_nearly_constant_nonzero_level():
    X, _ = series()
    m = Lebre056Guarded(2)
    run(m, X[:300], np.full(300, 10_000.0))
    assert m._m1.sdy == pytest.approx(100.0)
    assert m._m1.rebases == 0

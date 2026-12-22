import numpy as np
import pytest

from mems_validation import (
    common_band,
    compare,
    noise_density,
    simulate,
    true_response,
    usable_band,
)

FS = 10_000


def test_known_response_is_recovered():
    r = compare(*simulate(seed=1), FS)
    band = (r.frequency > 20) & (r.frequency < 2500)
    truth = true_response(r.frequency, FS, 1500)
    assert r.gain[band] == pytest.approx(np.abs(truth)[band], abs=0.03)
    phase = np.degrees(np.unwrap(np.angle(truth)))
    assert r.phase_deg[band] == pytest.approx(phase[band], abs=3)


def test_identical_sensors_agree_everywhere():
    x, _ = simulate(seed=2)
    r = compare(x, x, FS)
    assert r.amplitude_error == pytest.approx(0, abs=1e-6)
    assert usable_band(r)[1] == pytest.approx(FS / 2)


def test_band_ends_where_the_true_error_reaches_the_limit():
    r = compare(*simulate(seconds=120, noise=0.02, seed=3), FS)
    f = np.linspace(10, 3000, 20_000)
    expected = f[np.argmax(np.abs(true_response(f, FS, 1500)) < 0.95)]
    assert usable_band(r)[1] == pytest.approx(expected, rel=0.08)


def test_wrong_sensitivity_leaves_no_usable_band():
    assert usable_band(compare(*simulate(sensitivity=0.8), FS)) is None


def test_noise_shortens_or_removes_the_band():
    assert usable_band(compare(*simulate(noise=2.0), FS)) is None


def test_common_band_is_the_worst_case():
    assert common_band([(10, 900), (12, 700)]) == (12, 700)
    assert common_band([(10, 900), None]) is None


def test_noise_density_of_white_noise():
    x = np.random.default_rng(0).normal(0, 0.1, 200_000)
    assert noise_density(x, FS, (100, 4000)) == pytest.approx(0.1 / np.sqrt(FS / 2), rel=0.05)


def test_mismatched_records_are_refused():
    with pytest.raises(ValueError):
        compare(np.zeros(100_000), np.zeros(99_999), FS)
    with pytest.raises(ValueError):
        compare(np.zeros(100), np.zeros(100), FS)

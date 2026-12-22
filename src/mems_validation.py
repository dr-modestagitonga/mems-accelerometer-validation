"""Find the frequency range over which a low-cost accelerometer can be trusted.

Both sensors measure the same motion. The transfer function from the reference to the
sensor under test gives amplitude error and phase lag at each frequency, and coherence
shows where noise makes the comparison unreliable.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.signal import butter, coherence, csd, sosfiltfilt, sosfreqz, welch
from scipy.signal import sosfilt as _filter


@dataclass(frozen=True)
class Response:
    """Sensor response relative to the reference."""

    frequency: np.ndarray
    gain: np.ndarray
    phase_deg: np.ndarray
    coherence: np.ndarray

    @property
    def amplitude_error(self) -> np.ndarray:
        """Amplitude error in percent."""
        return 100 * (self.gain - 1)


def compare(reference, sensor, fs: float, segment: int = 2048) -> Response:
    """Estimate the response from simultaneous records in the same units."""
    x, y = np.asarray(reference, dtype=float), np.asarray(sensor, dtype=float)
    if x.shape != y.shape or x.ndim != 1:
        raise ValueError("both records must be one-dimensional and the same length")
    if x.size < 8 * segment:
        raise ValueError("records must hold at least eight segments")
    if not (np.isfinite(x).all() and np.isfinite(y).all()):
        raise ValueError("records contain missing or infinite values")
    options = {"fs": fs, "nperseg": segment}
    f, cross = csd(x, y, **options)
    transfer = cross / welch(x, **options)[1]
    _, agreement = coherence(x, y, **options)
    phase = np.degrees(np.unwrap(np.angle(transfer)))
    return Response(f[1:], np.abs(transfer[1:]), phase[1:], agreement[1:])


def usable_band(
    response: Response,
    max_error: float = 5.0,
    min_coherence: float = 0.95,
    start: float = 10.0,
) -> tuple[float, float] | None:
    """Longest unbroken band, beginning at ``start`` Hz, that meets both limits.

    Returns None when the sensor already fails at ``start``.
    """
    above = response.frequency >= start
    good = (np.abs(response.amplitude_error) <= max_error) & (response.coherence >= min_coherence)
    f, good = response.frequency[above], good[above]
    if good.size == 0 or not good[0]:
        return None
    end = f.size if good.all() else int(np.argmin(good))
    return float(f[0]), float(f[end - 1])


def common_band(bands) -> tuple[float, float] | None:
    """Band that holds for every remount of the sensor."""
    bands = list(bands)
    if not bands or any(b is None for b in bands):
        return None
    low, high = max(b[0] for b in bands), min(b[1] for b in bands)
    return (low, high) if low < high else None


def noise_density(quiet_record, fs: float, band: tuple[float, float]) -> float:
    """Median noise density (units per root Hz) of a record taken with nothing moving."""
    f, p = welch(np.asarray(quiet_record, dtype=float), fs=fs, nperseg=2048)
    keep = (f >= band[0]) & (f <= band[1])
    if not keep.any():
        raise ValueError("no spectral lines fall inside the band")
    return float(np.sqrt(np.median(p[keep])))


def simulate(
    fs: float = 10_000,
    seconds: float = 30.0,
    cutoff: float = 1500.0,
    sensitivity: float = 1.0,
    noise: float = 0.05,
    seed: int = 0,
) -> tuple[np.ndarray, np.ndarray]:
    """Simulate a reference and a sensor with a second-order low-pass response."""
    rng = np.random.default_rng(seed)
    n = int(fs * seconds)
    shape = butter(2, (5, 0.4 * fs), btype="bandpass", fs=fs, output="sos")
    motion = sosfiltfilt(shape, rng.standard_normal(n))
    motion /= motion.std()
    sensor = sensitivity * _filter(butter(2, cutoff, fs=fs, output="sos"), motion)
    return motion + 0.002 * rng.standard_normal(n), sensor + noise * rng.standard_normal(n)


def true_response(frequency, fs: float, cutoff: float) -> np.ndarray:
    """Exact complex response of the simulated sensor, for checking the estimate."""
    return sosfreqz(butter(2, cutoff, fs=fs, output="sos"), worN=np.asarray(frequency), fs=fs)[1]

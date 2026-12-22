# MEMS Accelerometer Validation

[![tests](https://github.com/dr-modestagitonga/mems-accelerometer-validation/actions/workflows/tests.yml/badge.svg)](https://github.com/dr-modestagitonga/mems-accelerometer-validation/actions/workflows/tests.yml)
[![licence: MIT](https://img.shields.io/badge/licence-MIT-7b1931.svg)](LICENSE)

**Amplitude error, phase lag and usable frequency range of a low-cost accelerometer against a reference.**

Low-cost accelerometers make vibration teaching affordable, but only within a limited frequency range. This package compares one with a calibrated reference on the same housing and reports the range where its error stays within a limit you set. Repeating the test after remounting shows how much of the error comes from the mounting.

![Result of the example](docs/figure.png)

## Install

```bash
git clone https://github.com/dr-modestagitonga/mems-accelerometer-validation.git
cd mems-accelerometer-validation
pip install -e ".[dev]"
```

Python 3.10 or later.

## Use

```python
from mems_validation import compare, simulate, usable_band

reference, sensor = simulate(cutoff=1500, seed=1)
response = compare(reference, sensor, fs=10_000)
low, high = usable_band(response, max_error=5.0)
print(f"within 5% from {low:.0f} to {high:.0f} Hz")
```

Run `python examples/demo.py` to redraw the figure. It prints:

```text
mount 1: within 5% from 15 to 903 Hz
mount 2: within 5% from 15 to 825 Hz
mount 3: within 5% from 15 to 967 Hz
range that held on every mount: 15 to 825 Hz
```

## How it is checked

- A known sensor response is recovered in amplitude and phase.
- The usable range ends where the true error reaches the limit.
- A sensor with the wrong sensitivity, or too much noise, is given no usable range.
- Noise density of a known white noise is recovered.

Run the checks with `pytest`.

## Limits

- The reference is assumed correct. Its own calibration error adds to the result.
- Both sensors must be sampled at the same instant. A timing offset appears as phase lag.
- This is a comparison method, not an accredited calibration.

## Background

This project relates to my current work on low-cost vibration monitoring for teaching laboratories. It is new code written in 2026 with simulated examples. It does not contain thesis code, plant records or research data.

## References

- ISO 16063-21, *Vibration calibration by comparison to a reference transducer*.
- Bendat, J. S. and Piersol, A. G. *Random Data: Analysis and Measurement Procedures*. Wiley.

## Author

**Dr. Modesta Gitonga**, Senior Lecturer in Mechanical Engineering, JKUAT, Kenya
[ORCID](https://orcid.org/0009-0000-1687-0674) · [GitHub](https://github.com/dr-modestagitonga) · [LinkedIn](https://www.linkedin.com/in/dr-modesta-nkatha-b49b52457/)

Code, tests and documentation were prepared with help from Claude, an AI assistant by Anthropic. The author is responsible for the work.

To cite it, use the "Cite this repository" button on GitHub or [CITATION.cff](CITATION.cff). Released under the [MIT Licence](LICENSE).

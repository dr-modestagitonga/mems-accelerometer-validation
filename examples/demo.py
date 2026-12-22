"""Run the example, print the results and save the figure in docs/."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from mems_validation import common_band, compare, simulate, usable_band

RED, INK, GREY = "#7b1931", "#1a1b1e", "#8a8d93"
plt.rcParams.update(
    {
        "axes.prop_cycle": plt.cycler(color=[RED, INK, GREY]),
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titlelocation": "left",
        "legend.frameon": False,
        "font.size": 10,
    }
)

fs, responses = 10_000, []
for mount, cutoff in enumerate((1500, 1380, 1590), start=1):
    r = compare(*simulate(cutoff=cutoff, noise=0.03, seconds=60, seed=mount), fs)
    responses.append(r)
    low, high = usable_band(r)
    print(f"mount {mount}: within 5% from {low:.0f} to {high:.0f} Hz")
low, high = common_band(usable_band(r) for r in responses)
print(f"range that held on every mount: {low:.0f} to {high:.0f} Hz")
fig, axes = plt.subplots(2, 1, figsize=(8, 5.6), sharex=True)
for i, r in enumerate(responses):
    style = {"lw": 1.2, "color": (RED, INK, GREY)[i], "label": f"Mount {i + 1}"}
    axes[0].semilogx(r.frequency, r.amplitude_error, **style)
    axes[1].semilogx(r.frequency, r.phase_deg, **style)
axes[0].axhspan(-5, 5, color=RED, alpha=0.1, lw=0)
axes[0].set(ylabel="Amplitude error (%)", ylim=(-60, 20), xlim=(10, 3000))
axes[0].set_title("Shaded: within 5% of the reference")
axes[0].legend(loc="lower left")
axes[1].set(xlabel="Frequency (Hz)", ylabel="Phase (degrees)", ylim=(-160, 20))
out = Path(__file__).resolve().parents[1] / "docs" / "figure.png"
out.parent.mkdir(exist_ok=True)
fig.tight_layout()
fig.savefig(out, dpi=150)

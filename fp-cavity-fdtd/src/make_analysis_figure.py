"""Create supplementary plots and exact metrics for the FP cavity report."""

import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)
data = np.load(ROOT / "results" / "fp_cavity_spectrum.npz")
summary = json.loads((ROOT / "results" / "fp_cavity_results.json").read_text())
wavelength_nm = data["wavelength_nm"]
fdtd = data["transmission_fdtd"]
tmm = data["transmission_tmm"]
centers = np.array([item["center_nm"] for item in summary["fdtd_resonances"]])
frequencies_thz = 299792.458 / centers  # c in um/s divided by nm gives THz after scaling.
frequency_gaps = frequencies_thz[:-1] - frequencies_thz[1:]
labels = [f"{centers[i]:.1f} -> {centers[i+1]:.1f} nm" for i in range(len(centers) - 1)]

fig, (zoom_axis, fsr_axis) = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw={"width_ratios": [1.25, 1]})
selected = (wavelength_nm >= 1544) & (wavelength_nm <= 1556)
zoom_axis.plot(wavelength_nm[selected], fdtd[selected], color="#145a86", lw=2, label="FDTD")
zoom_axis.plot(wavelength_nm[selected], tmm[selected], color="#d1495b", lw=1.6, ls="--", label="TMM")
zoom_axis.axvline(1550.1212979369468, color="#145a86", alpha=0.25, lw=1)
zoom_axis.axvline(1550.0026124764904, color="#d1495b", alpha=0.25, lw=1)
zoom_axis.set_xlabel("wavelength (nm)")
zoom_axis.set_ylabel("normalized transmission")
zoom_axis.set_title("Central resonance: FDTD versus TMM")
zoom_axis.set_ylim(-0.02, 1.08)
zoom_axis.grid(alpha=0.25)
zoom_axis.legend(loc="center right")

bars = fsr_axis.bar(labels, frequency_gaps, color=["#739bd0", "#d36565", "#739bd0"], width=0.65)
mean_gap = float(np.mean(frequency_gaps))
fsr_axis.axhline(mean_gap, color="#333333", ls="--", lw=1, label=f"mean = {mean_gap:.3f} THz")
for bar, value in zip(bars, frequency_gaps):
    fsr_axis.text(bar.get_x() + bar.get_width() / 2, value + 0.04, f"{value:.3f}", ha="center", fontsize=10)
fsr_axis.set_ylabel("adjacent resonance spacing (THz)")
fsr_axis.set_title("Free spectral range in the frequency domain")
fsr_axis.set_ylim(0, max(frequency_gaps) + 2.5)
fsr_axis.grid(axis="y", alpha=0.25)
fsr_axis.legend(loc="upper right")
fsr_axis.tick_params(axis="x", rotation=15)
fig.tight_layout()
fig.savefig(OUT / "fp_cavity_analysis.png", dpi=180)
plt.close(fig)

metrics = {
    "fdtd_centers_nm": centers.tolist(),
    "resonance_frequencies_thz": frequencies_thz.tolist(),
    "frequency_gaps_thz": frequency_gaps.tolist(),
    "mean_frequency_gap_thz": mean_gap,
    "std_frequency_gap_thz": float(np.std(frequency_gaps)),
    "ideal_empty_cavity_fsr_thz_at_1550nm": 299792458.0 / (2 * 9.3e-6) / 1e12,
    "ideal_empty_cavity_fsr_nm_at_1550nm": 1550.0**2 / (2 * 9300.0),
    "time_step_fs": 0.99 * 20e-9 / (299792458.0 * np.sqrt(2)) * 1e15,
    "total_physical_time_ps": 0.99 * 20e-9 / (299792458.0 * np.sqrt(2)) * 120000 * 1e12,
    "spectrum_rmse": float(np.sqrt(np.mean((fdtd - tmm) ** 2))),
    "spectrum_mae": float(np.mean(np.abs(fdtd - tmm))),
    "spectrum_max_difference": float(np.max(np.abs(fdtd - tmm))),
    "spectrum_max_difference_wavelength_nm": float(wavelength_nm[np.argmax(np.abs(fdtd - tmm))]),
}
(OUT / "analysis_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
print(json.dumps(metrics, indent=2))

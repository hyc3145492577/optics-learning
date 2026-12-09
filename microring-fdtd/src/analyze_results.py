"""Analyze the saved microring spectrum without rerunning FDTD."""

import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import curve_fit
from scipy.signal import find_peaks

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"


def dip_model(wavelength, center, fwhm, depth, baseline):
    """Lorentzian transmission dip used for resonance fitting."""
    return baseline - depth / (1.0 + ((wavelength - center) / (fwhm / 2.0)) ** 2)


def analyze() -> dict:
    """Detect resonances, fit linewidths, and export figures and tables."""
    data = np.load(RESULTS_DIR / "microring.npz")
    if "wavelength_nm" in data:
        wavelength_nm = np.asarray(data["wavelength_nm"], dtype=np.float64)
    else:
        wavelength_nm = np.asarray(data["wavelength_um"], dtype=np.float64) * 1000.0
    transmission = np.asarray(data["T"], dtype=np.float64)

    dip_indices, _ = find_peaks(-transmission, prominence=0.03)
    dip_indices = [i for i in dip_indices if transmission[i] < 0.95]

    fits = []
    for index in dip_indices:
        initial_center = wavelength_nm[index]
        window = (wavelength_nm > initial_center - 4.0) & (wavelength_nm < initial_center + 4.0)
        local_wavelength = wavelength_nm[window]
        local_transmission = transmission[window]
        initial_guess = [initial_center, 1.0, 0.4, 1.0]
        bounds = (
            [initial_center - 2.0, 0.05, 0.0, 0.5],
            [initial_center + 2.0, 8.0, 1.0, 1.5],
        )
        try:
            parameters, _ = curve_fit(
                dip_model,
                local_wavelength,
                local_transmission,
                p0=initial_guess,
                bounds=bounds,
                maxfev=50000,
            )
            center, fwhm, depth, baseline = parameters
            residual = float(
                np.sqrt(np.mean((dip_model(local_wavelength, *parameters) - local_transmission) ** 2))
            )
            extinction_db = 10.0 * np.log10(baseline / max(baseline - depth, 1e-9))
            fits.append(
                {
                    "center_nm": float(center),
                    "fwhm_nm": float(fwhm),
                    "Q": float(center / fwhm),
                    "depth": float(depth),
                    "extinction_dB": float(extinction_db),
                    "resid": residual,
                }
            )
        except Exception as exc:
            fits.append({"center_nm": float(initial_center), "fit_error": str(exc)[:80]})

    # Exclude very narrow or shallow truncation sidelobes.
    resonances = sorted(
        [
            fit
            for fit in fits
            if "fit_error" not in fit and 0.1 < fit["fwhm_nm"] < 4.0 and fit["depth"] > 0.08
        ],
        key=lambda fit: fit["center_nm"],
    )
    fsr = [
        round(resonances[i + 1]["center_nm"] - resonances[i]["center_nm"], 3)
        for i in range(len(resonances) - 1)
    ]
    summary = {
        "n_resonances": len(resonances),
        "resonances": resonances,
        "fsr_nm_between_adjacent": fsr,
        "all_fits": fits,
    }
    (RESULTS_DIR / "microring_result.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=True) + "\n", encoding="utf-8"
    )

    with (RESULTS_DIR / "microring_spectrum.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["wavelength_nm", "transmission_T", "flux_ring", "flux_straight"])
        flux_ring = np.asarray(data["flux_ring"], dtype=np.float64)
        flux_straight = np.asarray(data["flux_straight"], dtype=np.float64)
        writer.writerows(zip(wavelength_nm, transmission, flux_ring, flux_straight))

    with (RESULTS_DIR / "microring_resonances.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["center_nm", "fwhm_nm", "Q", "depth", "extinction_dB", "resid"],
        )
        writer.writeheader()
        writer.writerows(resonances)

    print("=== Analysis results ===", flush=True)
    print(f"Detected dips: {len(fits)}; accepted resonances: {len(resonances)}", flush=True)
    for resonance in resonances:
        print(
            f"  center={resonance['center_nm']:.3f} nm  Q={resonance['Q']:.0f}  "
            f"FWHM={resonance['fwhm_nm']:.3f} nm  depth={resonance['depth']:.3f}  "
            f"extinction={resonance['extinction_dB']:.2f} dB  residual={resonance['resid']:.4f}",
            flush=True,
        )
    print(f"Adjacent FSR values (nm): {fsr}", flush=True)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(wavelength_nm, transmission, lw=1.2, color="#0b3d66")
    for resonance in resonances:
        ax.axvline(resonance["center_nm"], color="#d1495b", ls="--", lw=0.8, alpha=0.7)
    ax.set_xlabel("wavelength (nm)")
    ax.set_ylabel("transmission T")
    ax.set_title("Microring resonator through-port transmission (TorchFDTD, GPU)")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(RESULTS_DIR / "microring_T.png", dpi=130)
    plt.close(fig)
    print(f"Saved analysis outputs to {RESULTS_DIR}", flush=True)
    return summary


if __name__ == "__main__":
    analyze()

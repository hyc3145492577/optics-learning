"""Simulate a lossless Fabry-Perot cavity with two dielectric Bragg mirrors.

The 2D Ez scene is uniform and periodic along y, so it represents normal
incidence on a one-dimensional multilayer while using the full FDTD solver.
An empty scene provides the incident-flux normalization. A normal-incidence
transfer-matrix calculation is included as an independent analytical check.
All distances in the TorchFDTD project are in micrometres.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import torch
from torchfdtd import (
    Boundaries,
    BoundaryFace,
    FieldMonitor,
    Material,
    Project,
    Region,
    Simulation,
    Source,
    SpectrumSettings,
    Structure,
)

C0 = 299_792_458.0
ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
CONFIGS = ROOT / "configs"
RESULTS.mkdir(exist_ok=True)
CONFIGS.mkdir(exist_ok=True)

DESIGN_WAVELENGTH_UM = 1.55
CAVITY_LENGTH_UM = 9.3
N_HIGH = 3.48
N_LOW = 1.44
DBR_PAIRS = 2
MESH_UM = 0.02
STEPS = 120_000
SOURCE_X_UM = -7.5
OUTPUT_X_UM = 7.5
SPAN_Y_UM = 0.2


def nominal_layers() -> tuple[list[tuple[str, float]], list[tuple[str, float]]]:
    """Return left and right mirror layers in propagation order."""
    high = ("high", DESIGN_WAVELENGTH_UM / (4.0 * N_HIGH))
    low = ("low", DESIGN_WAVELENGTH_UM / (4.0 * N_LOW))
    left = [high, low] * DBR_PAIRS
    right = list(reversed(left))
    return left, right


def build_project(with_cavity: bool) -> Project:
    periodic_y = Boundaries(
        y_min=BoundaryFace(kind="periodic"),
        y_max=BoundaryFace(kind="periodic"),
    )
    region = Region(
        dimension="2d",
        size=(18.0, SPAN_Y_UM, 1.0),
        mesh=MESH_UM,
        steps=STEPS,
        pml_cells=30,
        courant_factor=0.99,
        background_index=1.0,
        material_sampling="yee",
        interface_method="staircase",
        boundaries=periodic_y,
        backend="cuda",
        precision="float32",
        field="Ez",
        slice_axis="z",
    )

    structures: list[Structure] = []
    if with_cavity:
        left, right = nominal_layers()
        left_thickness = sum(thickness for _, thickness in left)
        cursor = -CAVITY_LENGTH_UM / 2.0 - left_thickness
        for index, (material, thickness) in enumerate(left):
            structures.append(
                Structure(
                    id=f"left_{index}",
                    name=f"left_{index}_{material}",
                    kind="rectangle",
                    center=(cursor + thickness / 2.0, 0.0, 0.0),
                    size=(thickness, SPAN_Y_UM, 1.0),
                    material=material,
                )
            )
            cursor += thickness
        cursor = CAVITY_LENGTH_UM / 2.0
        for index, (material, thickness) in enumerate(right):
            structures.append(
                Structure(
                    id=f"right_{index}",
                    name=f"right_{index}_{material}",
                    kind="rectangle",
                    center=(cursor + thickness / 2.0, 0.0, 0.0),
                    size=(thickness, SPAN_Y_UM, 1.0),
                    material=material,
                )
            )
            cursor += thickness

    spectrum = SpectrumSettings(
        sampling="wavelength",
        wavelength_start=1.35,
        wavelength_stop=1.75,
        frequency_points=801,
        apodization="none",
    )
    monitors = [
        FieldMonitor(
            id="output",
            name="output",
            normal="x",
            center=(OUTPUT_X_UM, 0.0, 0.0),
            size=(0.0, SPAN_Y_UM, 1.0),
            spectrum=spectrum,
            dft_precision="float64",
        )
    ]
    sources = [
        Source(
            id="plane_wave",
            name="plane_wave",
            kind="plane",
            normal="x",
            direction="+",
            center=(SOURCE_X_UM, 0.0, 0.0),
            size=(0.0, SPAN_Y_UM, 0.0),
            amplitude=1.0,
            wavelength=DESIGN_WAVELENGTH_UM,
            pulse_cycles=4.0,
            component="Ez",
            injection="soft",
            extend_through_pml=True,
        )
    ]
    return Project(
        name="fp_cavity" if with_cavity else "empty_reference",
        region=region,
        materials=[Material(name="high", index=N_HIGH), Material(name="low", index=N_LOW)],
        structures=structures,
        sources=sources,
        monitors=monitors,
    )


def solve(project: Project) -> tuple[object, float]:
    torch.cuda.synchronize()
    start = time.perf_counter()
    result = Simulation(project).run()
    torch.cuda.synchronize()
    elapsed = time.perf_counter() - start
    print(
        f"[solve] {project.name}: {result.summary.get('seconds', float('nan')):.1f}s stepping; "
        f"total={elapsed:.1f}s; cells={result.summary.get('cells')}; "
        f"termination={result.summary.get('termination_reason')}",
        flush=True,
    )
    return result, elapsed


def tmm_transmission(wavelength_um: np.ndarray) -> np.ndarray:
    """Normal-incidence lossless transfer-matrix transmission in air."""
    left, right = nominal_layers()
    layers = left + [("air", CAVITY_LENGTH_UM)] + right
    indices = {"high": N_HIGH, "low": N_LOW, "air": 1.0}
    transmission = np.empty_like(wavelength_um, dtype=np.float64)
    for index, wavelength in enumerate(wavelength_um):
        matrix = np.eye(2, dtype=np.complex128)
        for material, thickness in layers:
            refractive_index = indices[material]
            phase = 2.0 * np.pi * refractive_index * thickness / wavelength
            cosine = np.cos(phase)
            sine = np.sin(phase)
            layer = np.array(
                [[cosine, 1j * sine / refractive_index],
                 [1j * refractive_index * sine, cosine]],
                dtype=np.complex128,
            )
            matrix = matrix @ layer
        a, b, c, d = matrix[0, 0], matrix[0, 1], matrix[1, 0], matrix[1, 1]
        denominator = a + b + c + d  # n_incident = n_substrate = 1
        amplitude = 2.0 / denominator
        transmission[index] = abs(amplitude) ** 2
    return transmission


def fit_resonances(wavelength_nm: np.ndarray, transmission: np.ndarray) -> list[dict]:
    """Locate transmission peaks and fit a local Lorentzian to each peak."""
    from scipy.optimize import curve_fit
    from scipy.signal import find_peaks

    peaks, properties = find_peaks(transmission, prominence=0.05, height=0.1)
    fits: list[dict] = []

    def model(x: np.ndarray, center: float, fwhm: float, amplitude: float, base: float):
        return base + amplitude / (1.0 + ((x - center) / (fwhm / 2.0)) ** 2)

    for peak in peaks:
        center0 = float(wavelength_nm[peak])
        left_distance = center0 - wavelength_nm[peaks[peaks < peak][-1]] if np.any(peaks < peak) else 150.0
        right_candidates = peaks[peaks > peak]
        right_distance = wavelength_nm[right_candidates[0]] - center0 if right_candidates.size else 150.0
        half_window = float(min(45.0, 0.35 * left_distance, 0.35 * right_distance))
        half_window = max(half_window, 8.0)
        selected = (wavelength_nm >= center0 - half_window) & (wavelength_nm <= center0 + half_window)
        x = wavelength_nm[selected]
        y = transmission[selected]
        baseline0 = float(np.percentile(y, 10))
        amplitude0 = max(float(transmission[peak] - baseline0), 0.1)
        try:
            parameters, _ = curve_fit(
                model,
                x,
                y,
                p0=[center0, 5.0, amplitude0, baseline0],
                bounds=([center0 - 10.0, 0.05, 0.0, 0.0],
                        [center0 + 10.0, 80.0, 1.5, 1.0]),
                maxfev=50_000,
            )
            center, fwhm, amplitude, base = (float(value) for value in parameters)
            residual = float(np.sqrt(np.mean((model(x, *parameters) - y) ** 2)))
            fits.append({
                "center_nm": center,
                "fwhm_nm": fwhm,
                "Q": center / fwhm,
                "peak_transmission": base + amplitude,
                "residual_rms": residual,
            })
        except Exception as error:
            fits.append({"center_nm": center0, "fit_error": str(error)})
    return fits


def save_plot(wavelength_nm: np.ndarray, fdtd: np.ndarray, tmm: np.ndarray, resonances: list[dict]) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    fig, (geometry_axis, spectrum_axis) = plt.subplots(
        2, 1, figsize=(11, 8), gridspec_kw={"height_ratios": [1, 3]}
    )
    left, right = nominal_layers()
    left_thickness = sum(thickness for _, thickness in left)
    cursor = -CAVITY_LENGTH_UM / 2.0 - left_thickness
    for material, thickness in left:
        color = "#d36565" if material == "high" else "#739bd0"
        geometry_axis.add_patch(Rectangle((cursor, 0), thickness, 1, facecolor=color, edgecolor="white"))
        cursor += thickness
    geometry_axis.add_patch(Rectangle(
        (-CAVITY_LENGTH_UM / 2.0, 0), CAVITY_LENGTH_UM, 1,
        facecolor="#f3f6f8", edgecolor="none"
    ))
    cursor = CAVITY_LENGTH_UM / 2.0
    for material, thickness in right:
        color = "#d36565" if material == "high" else "#739bd0"
        geometry_axis.add_patch(Rectangle((cursor, 0), thickness, 1, facecolor=color, edgecolor="white"))
        cursor += thickness
    geometry_axis.annotate("", xy=(-6.2, 0.5), xytext=(-8.0, 0.5), arrowprops={"arrowstyle": "->", "lw": 2})
    geometry_axis.text(-7.7, 0.62, "broadband input", fontsize=10)
    geometry_axis.annotate("9.3 um air cavity", xy=(0, 0.5), ha="center", va="center", fontsize=11)
    geometry_axis.set_xlim(-8.3, 8.3)
    geometry_axis.set_ylim(0, 1)
    geometry_axis.set_yticks([])
    geometry_axis.set_xlabel("x (um)")
    geometry_axis.set_title("Fabry-Perot cavity: two 2-pair quarter-wave DBR mirrors")
    geometry_axis.spines[["left", "right", "top"]].set_visible(False)

    spectrum_axis.plot(wavelength_nm, fdtd, color="#145a86", lw=1.5, label="TorchFDTD (CUDA)")
    spectrum_axis.plot(wavelength_nm, tmm, color="#d1495b", lw=1.2, ls="--", label="Transfer matrix (analytical)")
    for resonance in resonances:
        if "center_nm" in resonance and "Q" in resonance:
            spectrum_axis.axvline(resonance["center_nm"], color="#555555", alpha=0.2, lw=0.8)
            spectrum_axis.annotate(
                f"{resonance['center_nm']:.2f} nm\nQ = {resonance['Q']:.0f}",
                xy=(resonance["center_nm"], resonance["peak_transmission"]),
                xytext=(0, 12), textcoords="offset points", ha="center", fontsize=9,
            )
    spectrum_axis.set_xlim(wavelength_nm[0], wavelength_nm[-1])
    spectrum_axis.set_ylim(-0.03, 1.18)
    spectrum_axis.set_xlabel("wavelength (nm)")
    spectrum_axis.set_ylabel("normalized transmission")
    spectrum_axis.set_title("Fabry-Perot transmission spectrum")
    spectrum_axis.grid(alpha=0.25)
    spectrum_axis.legend(loc="center right")
    fig.tight_layout()
    fig.savefig(RESULTS / "fp_cavity_spectrum.png", dpi=160)
    plt.close(fig)


def main() -> None:
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is required for this simulation.")
    print(f"Torch {torch.__version__}; GPU: {torch.cuda.get_device_name(0)}", flush=True)
    cavity_project = build_project(True)
    reference_project = build_project(False)
    cavity_project.save(str(CONFIGS / "fp_cavity.json"))
    reference_project.save(str(CONFIGS / "empty_reference.json"))

    print("=== FP cavity ===", flush=True)
    cavity, cavity_seconds = solve(cavity_project)
    print("=== Empty reference ===", flush=True)
    reference, reference_seconds = solve(reference_project)

    frequency_hz = np.asarray(cavity.field_monitor("output")["frequency_hz"], dtype=np.float64)
    wavelength_nm = C0 / frequency_hz * 1e9
    cavity_flux = np.asarray(cavity.field_monitor("output")["flux"], dtype=np.float64)
    reference_flux = np.asarray(reference.field_monitor("output")["flux"], dtype=np.float64)
    transmission = cavity_flux / reference_flux
    order = np.argsort(wavelength_nm)
    wavelength_nm = wavelength_nm[order]
    transmission = transmission[order]
    cavity_flux = cavity_flux[order]
    reference_flux = reference_flux[order]
    analytical = tmm_transmission(wavelength_nm / 1000.0)

    fdtd_resonances = fit_resonances(wavelength_nm, transmission)
    tmm_resonances = fit_resonances(wavelength_nm, analytical)
    comparisons = []
    for fdtd_peak in fdtd_resonances:
        if "Q" not in fdtd_peak or not tmm_resonances:
            continue
        nearest = min(tmm_resonances, key=lambda item: abs(item["center_nm"] - fdtd_peak["center_nm"]))
        if "Q" not in nearest:
            continue
        comparisons.append({
            "fdtd_center_nm": fdtd_peak["center_nm"],
            "tmm_center_nm": nearest["center_nm"],
            "center_difference_nm": fdtd_peak["center_nm"] - nearest["center_nm"],
            "fdtd_Q": fdtd_peak["Q"],
            "tmm_Q": nearest["Q"],
        })

    np.savez(
        RESULTS / "fp_cavity_spectrum.npz",
        wavelength_nm=wavelength_nm,
        transmission_fdtd=transmission,
        transmission_tmm=analytical,
        cavity_flux=cavity_flux,
        reference_flux=reference_flux,
    )
    with (RESULTS / "fp_cavity_spectrum.csv").open("w", encoding="utf-8", newline="") as handle:
        import csv
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["wavelength_nm", "transmission_fdtd", "transmission_tmm", "cavity_flux", "reference_flux"])
        writer.writerows(zip(wavelength_nm, transmission, analytical, cavity_flux, reference_flux))
    with (RESULTS / "fp_cavity_resonances.csv").open("w", encoding="utf-8", newline="") as handle:
        import csv
        writer = csv.DictWriter(handle, fieldnames=["method", "center_nm", "fwhm_nm", "Q", "peak_transmission", "residual_rms"])
        writer.writeheader()
        for method, resonances in (("FDTD", fdtd_resonances), ("TMM", tmm_resonances)):
            for resonance in resonances:
                if "Q" in resonance:
                    writer.writerow({"method": method, **resonance})

    fsr = [fdtd_resonances[i + 1]["center_nm"] - fdtd_resonances[i]["center_nm"]
           for i in range(len(fdtd_resonances) - 1)
           if "Q" in fdtd_resonances[i] and "Q" in fdtd_resonances[i + 1]]
    summary = {
        "model": {
            "method": "2D Ez FDTD with periodic y boundaries; equivalent to normal-incidence multilayer",
            "backend": "cuda",
            "gpu": torch.cuda.get_device_name(0),
            "mesh_nm": MESH_UM * 1000.0,
            "time_steps": STEPS,
            "cavity_length_um": CAVITY_LENGTH_UM,
            "cavity_index": 1.0,
            "high_index": N_HIGH,
            "low_index": N_LOW,
            "dbr_pairs_per_mirror": DBR_PAIRS,
            "design_wavelength_nm": DESIGN_WAVELENGTH_UM * 1000.0,
            "quarter_wave_high_nm": DESIGN_WAVELENGTH_UM / (4.0 * N_HIGH) * 1000.0,
            "quarter_wave_low_nm": DESIGN_WAVELENGTH_UM / (4.0 * N_LOW) * 1000.0,
            "wavelength_scan_nm": [1350.0, 1750.0],
            "wavelength_samples": len(wavelength_nm),
        },
        "runtime_seconds": {"cavity": cavity_seconds, "empty_reference": reference_seconds},
        "fdtd_resonances": fdtd_resonances,
        "tmm_resonances": tmm_resonances,
        "fdtd_fsr_nm_between_adjacent": fsr,
        "comparisons": comparisons,
        "max_absolute_spectrum_difference": float(np.max(np.abs(transmission - analytical))),
        "transmission_range_fdtd": [float(np.min(transmission)), float(np.max(transmission))],
        "scope": "Lossless nondispersive numerical demonstration, not an experimental measurement.",
    }
    (RESULTS / "fp_cavity_results.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    save_plot(wavelength_nm, transmission, analytical, fdtd_resonances)

    print("\n=== FDTD resonances ===", flush=True)
    for resonance in fdtd_resonances:
        if "Q" in resonance:
            print(f"center={resonance['center_nm']:.3f} nm; FWHM={resonance['fwhm_nm']:.3f} nm; Q={resonance['Q']:.1f}", flush=True)
    print(f"FSR (nm): {fsr}", flush=True)
    print(f"Results: {RESULTS}", flush=True)


if __name__ == "__main__":
    main()

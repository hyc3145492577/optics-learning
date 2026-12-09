"""Run a 2D microring resonator FDTD simulation with TorchFDTD on CUDA.

The model follows the geometry and normalization protocol of the official
TorchFDTD/MEEP microring comparison example. Two simulations are required:
one with the ring and one with only the straight bus waveguide.
"""

import time
from pathlib import Path

import numpy as np
import torch
from torchfdtd import (
    FieldMonitor,
    Material,
    Project,
    Region,
    Simulation,
    Source,
    SpectrumSettings,
    Structure,
)

C0 = 299792458.0
ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"
CONFIGS_DIR = ROOT / "configs"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)
CONFIGS_DIR.mkdir(parents=True, exist_ok=True)


def build_project(with_ring: bool) -> Project:
    """Build either the ring-plus-bus project or the straight-bus reference."""
    region = Region(
        dimension="2d",
        size=(18.0, 15.024, 1.0),
        mesh=0.024,
        steps=89219,
        pml_cells=42,
        courant_factor=0.99,
        background_index=1.444,
        material_sampling="yee",
        interface_method="staircase",
        backend="cuda",
        precision="float32",
    )

    structures = [
        Structure(
            id="bus",
            name="bus",
            kind="rectangle",
            center=(0, -5.304, 0),
            size=(18.0, 0.5, 1),
            material="core",
        )
    ]
    if with_ring:
        structures.append(
            Structure(
                id="ring",
                name="ring",
                kind="ring",
                center=(0, 0, 0),
                radius=5.0,
                inner_radius=4.5,
                size=(1, 1, 1),
                material="core",
            )
        )

    spectrum = SpectrumSettings(
        sampling="wavelength",
        wavelength_start=1.5,
        wavelength_stop=1.6,
        frequency_points=401,
        apodization="none",
    )
    monitors = [
        FieldMonitor(
            id="in",
            name="in",
            normal="x",
            center=(-6.0, -5.304, 0),
            size=(0, 2.0, 1),
            spectrum=spectrum,
            dft_precision="float64",
        ),
        FieldMonitor(
            id="out",
            name="out",
            normal="x",
            center=(6.0, -5.304, 0),
            size=(0, 2.0, 1),
            spectrum=spectrum,
            dft_precision="float64",
        ),
    ]

    # A four-cycle Gaussian soft source centered at 1.55 um.
    dx = 0.024
    inner_width = (123 - 1 - 62) * dx
    pulse = {
        "wavelength": 1.55,
        "pulse_cycles": 4.0,
        "component": "Ez",
        "injection": "soft",
    }
    x, y0 = -7.512, -5.304
    sources = [
        Source(
            id="line",
            name="line",
            kind="plane",
            center=(x, y0, 0),
            size=(0, inner_width, 0),
            amplitude=1.0,
            **pulse,
        )
    ]
    for label, row in (("end_low", 61), ("end_high", 123)):
        y = row * dx - 15.024 / 2
        sources.append(
            Source(
                id=label,
                name=label,
                kind="point",
                center=(x, y, 0),
                amplitude=0.5,
                **pulse,
            )
        )

    return Project(
        name="microring" if with_ring else "straight_bus",
        region=region,
        materials=[Material(name="core", index=2.83), Material(name="clad", index=1.444)],
        structures=structures,
        sources=sources,
        monitors=monitors,
    )


def solve(project: Project):
    """Run one FDTD scene and print a short timing summary."""
    torch.cuda.synchronize()
    start = time.perf_counter()
    result = Simulation(project).run()
    elapsed = time.perf_counter() - start
    summary = result.summary
    print(
        f"[solve] {project.name}: {summary['seconds']:.1f}s stepping, "
        f"total {elapsed:.1f}s, cells={summary.get('cells')}, "
        f"termination={summary.get('termination_reason')}",
        flush=True,
    )
    return result


def main() -> None:
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is required for this simulation configuration.")

    print("Building projects...", flush=True)
    ring_project = build_project(with_ring=True)
    straight_project = build_project(with_ring=False)
    ring_project.save(str(CONFIGS_DIR / "microring.json"))
    straight_project.save(str(CONFIGS_DIR / "straight_bus.json"))

    print("=== Ring plus straight bus ===", flush=True)
    ring = solve(ring_project)
    print("=== Straight-bus normalization ===", flush=True)
    straight = solve(straight_project)

    frequency_hz = ring.field_monitor("out")["frequency_hz"]
    wavelength_nm = C0 / frequency_hz * 1e9
    flux_ring = np.asarray(ring.field_monitor("out")["flux"], dtype=np.float64)
    flux_straight = np.asarray(straight.field_monitor("out")["flux"], dtype=np.float64)
    transmission = flux_ring / flux_straight

    np.savez(
        RESULTS_DIR / "microring.npz",
        wavelength_nm=wavelength_nm,
        T=transmission,
        flux_ring=flux_ring,
        flux_straight=flux_straight,
    )
    print(f"Saved raw spectrum to {RESULTS_DIR / 'microring.npz'}", flush=True)

    from analyze_results import analyze

    analyze()


if __name__ == "__main__":
    main()

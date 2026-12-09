# Fabry–Pérot Cavity FDTD

A reproducible Fabry–Pérot (FP) cavity simulation using TorchFDTD on CUDA, with an independent normal-incidence transfer-matrix method (TMM) reference.

This project connects the full workflow: physical reasoning, quarter-wave DBR design, FDTD model construction, reference normalization, spectral fitting, analytical validation, and interpretation of numerical differences. All documentation and source comments are in English.

## Model at a Glance

| Item | Value |
| --- | --- |
| Cavity | 9.3 µm air gap |
| Mirrors | Two symmetric mirrors, each with two high/low index pairs |
| High-index layers | n = 3.48, nominal thickness 111.3506 nm |
| Low-index layers | n = 1.44, nominal thickness 269.0972 nm |
| Design wavelength | 1550 nm |
| FDTD formulation | 2D Ez, periodic y boundaries, normal incidence along x |
| Grid | 20 nm, 9000 cells |
| Time integration | 120,000 steps, approximately 5.604 ps |
| Spectrum | 1350–1750 nm, 801 samples |
| Verification | Empty-reference flux normalization and independent TMM |

The cavity length satisfies `2L/λ = 12` at 1550 nm for the ideal bare-cavity resonance condition. The DBR reflection phase and group delay make the actual multilayer cavity more general than this simple estimate.

## Main Results

Four transmission resonances were identified within the scanned range:

| FDTD center (nm) | FWHM (nm) | Q | TMM center (nm) | Center difference (nm) |
| ---: | ---: | ---: | ---: | ---: |
| 1360.670 | 3.838 | 354.5 | 1359.917 | +0.753 |
| 1449.390 | 3.778 | 383.7 | 1449.058 | +0.332 |
| **1550.121** | **3.992** | **388.4** | **1550.003** | **+0.119** |
| 1666.231 | 4.488 | 371.3 | 1666.065 | +0.166 |

The adjacent FDTD resonances have frequency spacings of 13.4867, 13.4411, and 13.4768 THz, with a mean of 13.4682 THz. The nearly constant spacing in the frequency domain supports the longitudinal-mode interpretation.

![FP cavity geometry and transmission spectrum](results/fp_cavity_spectrum.png)

## Documentation

- [Theory and numerical formulation](docs/THEORY.md): multiple-beam interference, total round-trip phase, Airy transmission, FSR, Q, finesse, DBR phase, FDTD, and TMM.
- [Simulation workflow](docs/SIMULATION_WORKFLOW.md): design decisions, program structure, actual commands, normalization, fitting, and output generation.
- [Results and analysis](docs/RESULTS_ANALYSIS.md): complete result tables, central-resonance comparison, frequency-domain FSR, errors, limitations, and recommended next steps.

## Repository Structure

```text
fp-cavity-fdtd/
├── src/
│   ├── fp_cavity.py
│   └── make_analysis_figure.py
├── configs/
│   ├── fp_cavity.json
│   └── empty_reference.json
├── results/
│   ├── fp_cavity_spectrum.npz
│   ├── fp_cavity_spectrum.csv
│   ├── fp_cavity_resonances.csv
│   ├── fp_cavity_results.json
│   ├── fp_cavity_spectrum.png
│   ├── fp_cavity_analysis.png
│   └── analysis_metrics.json
├── docs/
│   ├── THEORY.md
│   ├── SIMULATION_WORKFLOW.md
│   └── RESULTS_ANALYSIS.md
├── requirements.txt
└── README.md
```

## Run

Tested with Python 3.11, TorchFDTD 1.4.0, PyTorch 2.14.1+cu130, and an NVIDIA GeForce RTX 5060 Laptop GPU.

Install a CUDA-enabled PyTorch build appropriate for the local system, then install the remaining Python dependencies. From this directory:

```bash
python -m pip install -r requirements.txt
python src/fp_cavity.py
python src/make_analysis_figure.py
```

The main script runs two GPU simulations, writes the exported projects, regenerates the raw spectrum and resonance outputs, and creates the main spectrum figure. The second script creates the central-resonance/FSR analysis figure and additional numerical metrics. Existing generated result files are overwritten.

All project paths are relative to this directory; no fixed local installation path is embedded in the source.

## Scope

This is a lossless, nondispersive, normal-incidence numerical learning example. It is not an experimental measurement, a specific paper reproduction, or a demonstrated fabricated device. Grid, time-window, and fitting-window convergence tests have not yet been performed; see the results documentation for the resulting limitations.

## License

The original code and documentation inherit the MIT License of the parent `optics-learning` repository. TorchFDTD and other dependencies retain their respective licenses.

# Simulation Workflow

## 1. Objective

The objective is to demonstrate and verify a Fabry–Pérot cavity using a reproducible numerical workflow rather than only plotting an analytical formula. The program therefore combines:

1. a physical cavity design;
2. a TorchFDTD CUDA simulation;
3. an independent empty-reference normalization run;
4. an independent TMM spectrum;
5. resonance detection and linewidth fitting;
6. numerical checks and documented limitations.

## 2. Design Decisions

### Cavity length

The air gap is `9.3 µm`. At 1550 nm, `2L/λ = 12`, placing the ideal twelfth bare-cavity longitudinal mode at the design wavelength.

### Mirror design

Each mirror contains two pairs of quarter-wave layers. High-index layers use `n_H = 3.48`, and low-index layers use `n_L = 1.44`. The nominal thicknesses are 111.3506 and 269.0972 nm.

Two pairs provide moderate reflectivity and linewidths of a few nanometres. This makes the resonances resolvable with a practical teaching simulation. Increasing the number of pairs would narrow the lines and require longer time records and more careful convergence checks.

### Dimensionality

The scene is two-dimensional with Ez polarization, uniform structures along y, and periodic y boundaries. This is an efficient way to represent normal incidence on an effectively one-dimensional multilayer while retaining the full FDTD time-stepping implementation.

## 3. Geometry Construction

The cavity extends from `−L/2` to `+L/2`. The left mirror is assembled immediately to the left of the cavity in the order `H-L-H-L`. Its total thickness is computed from the individual layer thicknesses, and each rectangle is positioned sequentially.

The right mirror begins at `+L/2` and uses the reversed layer sequence. This produces a symmetric complete structure.

The source is at `x = −7.5 µm`; the output monitor is at `x = +7.5 µm`. Both are outside the mirror/cavity structure.

## 4. Numerical Settings

| Setting | Value |
| --- | --- |
| Region | 18.0 × 0.2 µm |
| Grid | 20 nm uniform mesh |
| Grid size | 900 × 10 = 9000 cells |
| x boundaries | 30 CPML cells |
| y boundaries | Periodic |
| Courant factor | 0.99 |
| Time steps | 120,000 per scene |
| Estimated time step | 0.04670 fs |
| Total physical time | Approximately 5.604 ps |
| Field precision | float32 |
| Monitor DFT precision | float64 |
| Backend | CUDA |

The 111.3506 nm high-index layer is only about 5.568 grid cells thick. Its noninteger cell thickness and staircase representation are important candidates for numerical differences between FDTD and continuous-thickness TMM.

## 5. Broadband Excitation and Spectrum

A soft plane-wave source uses a four-cycle Gaussian pulse centered at 1550 nm. The output spectrum contains 801 wavelength samples from 1350 to 1750 nm, giving a 0.5 nm sampling interval.

A field monitor records the spectral output flux. The main scene contains the complete cavity and mirrors. The reference scene uses the identical region, source, monitor, grid, and time settings but contains no cavity or mirror structures.

## 6. Program Structure

The main implementation is `src/fp_cavity.py`.

| Function | Responsibility |
| --- | --- |
| `nominal_layers()` | Define quarter-wave thicknesses and mirror ordering |
| `build_project(with_cavity)` | Build the complete scene or empty reference |
| `solve(project)` | Run one TorchFDTD CUDA simulation and report timing |
| `tmm_transmission(wavelength_um)` | Evaluate the independent analytical spectrum |
| `fit_resonances(...)` | Detect peaks and fit local Lorentzian line shapes |
| `save_plot(...)` | Create the geometry and spectrum figure |
| `main()` | Execute the complete workflow and save outputs |

The supplementary script `src/make_analysis_figure.py` loads the saved arrays and results. It creates a central-resonance zoom, computes adjacent-peak spacings in frequency, and writes additional spectrum metrics.

## 7. Actual Execution

The verified local environment was:

- Python 3.11;
- TorchFDTD 1.4.0;
- PyTorch 2.14.1+cu130;
- NVIDIA GeForce RTX 5060 Laptop GPU;
- CUDA available through PyTorch.

The original local Windows environment used micromamba. The actual execution command was:

```bash
MAMBA_ROOT_PREFIX=D:/Meep/mamba D:/Meep/micromamba.exe run -n torchfdtd python D:/Meep/fp_cavity/fp_cavity.py
```

The repository version uses portable paths and can be run from the project directory:

```bash
python src/fp_cavity.py
python src/make_analysis_figure.py
```

## 8. Run Records

| Scene | Cells | Steps | Termination | Measured time |
| --- | ---: | ---: | --- | ---: |
| Complete FP cavity | 9000 | 120,000 | `max_steps` | 21.759 s |
| Empty reference | 9000 | 120,000 | `max_steps` | 22.954 s |

The combined GPU run time was approximately 44.7 seconds. `max_steps` means that the requested number of time steps completed; it is not an error condition. The resulting 801 transmission samples were checked and contain no NaN or infinite values.

## 9. Resonance Detection and Fitting

The program calls `scipy.signal.find_peaks` with `prominence = 0.05` and `height = 0.1`. Each accepted peak receives a local Lorentzian fit:

\[
T_{\mathrm{fit}}(\lambda) = B +
\frac{A}{1 + ((\lambda-\lambda_0)/(\Delta\lambda/2))^2}.
\]

`B` is a local baseline, `A` is the fitted peak amplitude, `λ_0` is the center, and `Δλ` is the FWHM. The reported quality factor is `Q ≈ λ_0/Δλ`.

A strict FP spectrum is an Airy line shape with wavelength-dependent DBR parameters. A local Lorentzian is therefore an approximation, especially in the wings. Fit residuals are retained in the JSON and CSV outputs.

The fit allows a free baseline and does not constrain the peak to one. A fitted value slightly above one is therefore a fitting artifact, not optical gain or a violation of passivity.

## 10. Output Files

| File | Contents |
| --- | --- |
| `configs/fp_cavity.json` | Exported complete TorchFDTD project |
| `configs/empty_reference.json` | Exported normalization project |
| `results/fp_cavity_spectrum.npz` | Wavelength, FDTD/TMM transmission, and raw flux arrays |
| `results/fp_cavity_spectrum.csv` | Spreadsheet-ready spectrum |
| `results/fp_cavity_resonances.csv` | FDTD and TMM resonance parameters |
| `results/fp_cavity_results.json` | Model, runtimes, resonances, FSR, and comparison summary |
| `results/fp_cavity_spectrum.png` | Geometry and complete spectrum |
| `results/fp_cavity_analysis.png` | Central-resonance zoom and frequency-domain FSR |
| `results/analysis_metrics.json` | Frequency spacings, time estimates, and spectrum errors |

## 11. Verification Protocol

The verification is deliberately multi-level:

1. both FDTD scenes must finish normally;
2. every output transmission sample must be finite;
3. each FDTD resonance must have a corresponding TMM resonance;
4. the central design resonance must be close to 1550 nm;
5. adjacent resonances must be approximately equally spaced in frequency;
6. differences in linewidth and pointwise spectrum error must be disclosed rather than hidden by peak-position agreement.

This protocol supports a numerical learning result, but it does not replace grid/time convergence tests or experimental validation.

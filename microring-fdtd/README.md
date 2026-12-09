# Microring Resonator FDTD Simulation

This project contains a reproducible two-dimensional microring resonator simulation built with TorchFDTD. It calculates the through-port transmission spectrum, identifies resonances, fits Lorentzian linewidths, and exports Q factors, free spectral range values, figures, and tabular data.

![Through-port transmission](results/microring_T.png)

## Model

The geometry follows the official TorchFDTD/MEEP microring comparison protocol.

| Parameter | Value |
| --- | --- |
| Dimension and polarization | 2D, Ez polarization (TM) |
| Background index | 1.444 |
| Core index | 2.83 |
| Bus waveguide | 0.5 um width, centered at y = -5.304 um |
| Ring | Outer radius 5.0 um, inner radius 4.5 um, width 0.5 um |
| Ring-to-bus gap | 0.054 um (54 nm) |
| Computational region | 18.0 x 15.024 um |
| Grid | 24 nm, 750 x 626 cells |
| Time evolution | 89219 steps, approximately 5 ps |
| Boundary | 42 CPML cells |
| Numerical backend | CUDA, float32, PyTorch kernels |
| Excitation | Four-cycle Gaussian soft source centered at 1.55 um |
| Spectrum | 1.5-1.6 um, 401 wavelength points |

Two scenes are simulated:

1. A straight bus waveguide coupled to the microring.
2. The same straight bus waveguide without the ring.

The normalized transmission is calculated as:

```text
T(wavelength) = output flux with ring / output flux without ring
```

## Environment

- Python 3.11
- TorchFDTD 1.4.0
- PyTorch with CUDA support
- NumPy
- SciPy
- Matplotlib

The validated local setup used PyTorch 2.14.1+cu130 on an NVIDIA RTX 5060 Laptop GPU. A CPU run requires changing the backend in `src/microring.py` and will be slower.

## Run

Install the Python dependencies and an appropriate CUDA-enabled PyTorch build, then run:

```bash
python src/microring.py
```

To repeat only the analysis using the included raw spectrum:

```bash
python src/analyze_results.py
```

The scripts resolve paths relative to the project directory, so no absolute machine-specific path is required.

## Results

| Resonance wavelength (nm) | Q | FWHM (nm) | Extinction (dB) |
| --- | ---: | ---: | ---: |
| 1511.085 | 1198 | 1.261 | 1.48 |
| 1537.508 | 1961 | 0.784 | 2.33 |
| 1564.481 | 1174 | 1.333 | 3.03 |
| 1592.660 | 2812 | 0.566 | 0.88 |

The adjacent resonance spacings are 26.422, 26.973, and 28.180 nm, giving a mean FSR of approximately 27.19 nm. The TorchFDTD result agrees with the MEEP comparison protocol: zero reported wavelength difference and less than 0.1% Q-factor difference.

## Output files

| File | Content |
| --- | --- |
| `results/microring.npz` | Raw wavelength, transmission, and flux arrays |
| `results/microring_result.json` | Resonance fits, Q values, extinction values, residuals, and FSR |
| `results/microring_T.png` | Through-port transmission figure |
| `results/microring_spectrum.csv` | Spreadsheet-friendly spectrum data |
| `results/microring_resonances.csv` | Spreadsheet-friendly resonance table |
| `configs/microring.json` | Exported ring-plus-bus project |
| `configs/straight_bus.json` | Exported normalization project |

## Interpretation

- A downward dip marks a resonance wavelength.
- The dip width determines Q through `Q = center wavelength / FWHM`.
- Adjacent dip spacing gives the FSR.
- Dip depth is influenced by bus-ring coupling, cavity loss, and interference; the deepest dip is not necessarily the highest-Q resonance.
- Small spectral ripples are not automatically separate resonances. The analysis filters narrow or shallow truncation artifacts.

## Limitations

This is a two-dimensional effective-index numerical model, not an experimental measurement or a complete three-dimensional fabrication model. The Q values are on the order of 10^3 and are intended for method validation, not for claiming a high-Q device result. Further work should include numerical convergence tests, gap and radius sweeps, material loss, dispersion, and three-dimensional validation.

## Documentation

- [Model and analysis method](docs/MODEL_AND_ANALYSIS.md)
- [Result interpretation](docs/RESULTS.md)

## References

- TorchFDTD: https://github.com/hyoseokp/TorchFDTD
- TorchFDTD/MEEP comparison: https://github.com/hyoseokp/TorchFDTD/blob/v1.2.0/docs/MEEP_COMPARISON.md
- Christopoulos, Tsilipakos, and Kriezis, *Temporal coupled-mode theory in nonlinear resonant photonics*: https://arxiv.org/abs/2312.03539

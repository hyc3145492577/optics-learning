# Results and Analysis

## 1. Complete Spectrum

Four transmission resonances were identified within the 1350–1750 nm scan. Between the peaks, transmission is strongly suppressed by the DBR mirrors. The FDTD and TMM spectra show the same resonance pattern and similar peak shapes.

![Complete FP cavity spectrum](../results/fp_cavity_spectrum.png)

The raw FDTD samples span transmission values from 0.003177792 to 0.996558567. Fitted peak transmission values are close to one, as expected for a symmetric lossless cavity at resonance. The largest fitted value, approximately 1.000087, results from a free-baseline fit whose peak was not constrained to one; it does not represent gain.

## 2. Resonance Table

All values below come from local Lorentzian fits to the saved spectra. Displayed precision is not a claim of experimental or numerical uncertainty.

| Peak | FDTD center (nm) | FDTD FWHM (nm) | FDTD Q | TMM center (nm) | Difference (nm) | TMM FWHM (nm) | TMM Q |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1360.669689 | 3.838327 | 354.4955 | 1359.916651 | +0.753038 | 3.415499 | 398.1604 |
| 2 | 1449.389668 | 3.777580 | 383.6820 | 1449.057806 | +0.331862 | 3.596189 | 402.9426 |
| 3 | 1550.121298 | 3.991505 | 388.3551 | 1550.002612 | +0.118685 | 4.025434 | 385.0523 |
| 4 | 1666.230776 | 4.488079 | 371.2570 | 1666.064931 | +0.165845 | 4.753991 | 350.4560 |

All four FDTD centers are slightly red-shifted relative to TMM. The largest absolute center difference is 0.753038 nm, corresponding to a relative difference of only about 0.05537%.

The linewidths do not agree as tightly as the peak positions. FDTD FWHM relative differences are approximately +12.38%, +5.04%, −0.84%, and −5.59%. Q differences are approximately −10.97%, −4.78%, +0.86%, and +5.94%. It is therefore accurate to describe the peak positions as highly consistent, but not to claim that the complete spectra or all linewidths agree exactly.

## 3. Central Design Resonance

The central FDTD result is:

- center: **1550.121298 nm**;
- FWHM: **3.991505 nm**;
- Q: **388.3551**.

The corresponding TMM result is:

- center: **1550.002612 nm**;
- FWHM: **4.025434 nm**;
- Q: **385.0523**.

The center difference is +0.118685 nm and the Q difference is approximately +0.8578%. This is the most direct numerical check of the design target.

![Central resonance and frequency-domain FSR](../results/fp_cavity_analysis.png)

The left panel shows the central peak at an expanded wavelength scale. The small center shift is visible, while the peak top and both wings remain closely aligned.

## 4. Free Spectral Range

The resonance frequencies, computed using `ν = c/λ`, are 220.327138, 206.840482, 193.399354, and 179.922531 THz.

| Adjacent FDTD centers (nm) | Wavelength spacing (nm) | Frequency spacing (THz) |
| --- | ---: | ---: |
| 1360.670 → 1449.390 | 88.719979 | 13.486655 |
| 1449.390 → 1550.121 | 100.731630 | 13.441128 |
| 1550.121 → 1666.231 | 116.109478 | 13.476824 |

The mean frequency spacing is **13.468202 THz**, with a standard deviation of approximately **0.019561 THz**. The range of the three spacings is only **0.045527 THz**, or about **0.3380%** of the mean. This supports an approximately uniform longitudinal-mode spacing in the frequency domain.

The increasing wavelength spacing is largely explained by the nonlinear relation `ν = c/λ` and the local conversion factor `λ²/c`. DBR reflection-phase dispersion changes the absolute spacing and contributes to the remaining nonuniformity.

The bare 9.3 µm air-cavity estimate is 16.117874 THz. The measured mean FDTD spacing is about 16.44% lower. Writing the result as `c/(2L_eff)` gives

\[
L_{\mathrm{eff}} \approx 11.129639\ \mu\mathrm m.
\]

This exceeds the geometric air gap and illustrates the DBR group-delay/effective-penetration contribution. It should not be interpreted as a physically uniform extra layer with that exact thickness; it is an equivalent-length description of the local mode spacing.

## 5. Spectrum Difference Metrics

| Metric | Value | Interpretation |
| --- | ---: | --- |
| Mean absolute error | 0.007523787 | Mean absolute difference over 801 samples |
| Root-mean-square error | 0.028470065 | More sensitive to large local differences |
| Maximum absolute difference | 0.304979165 | Occurs near 1361.5 nm on a steep resonance flank |

The maximum pointwise difference is approximately 30.5 percentage points of normalized transmission. It must be disclosed, but it should not be interpreted in isolation. Near a narrow and steep resonance flank, a sub-nanometre center shift can produce a large difference at a fixed wavelength. Peak correspondence, central wavelength, linewidth, and the complete curve should therefore be evaluated together.

The first peak lies only about 10.67 nm above the lower scan boundary. Its fitting window is more affected by the boundary than the central peaks, which is a specific reason to recheck its linewidth and Q with a wider scan.

## 6. Candidate Sources of Numerical Difference

### Grid discretization

The 20 nm grid samples the 111.3506 nm high-index layers with about 5.568 cells and the 269.0972 nm low-index layers with about 13.455 cells. Neither thickness is an integer number of cells. Yee material sampling and staircase interfaces can shift the effective optical thickness and phase.

### Finite time window

The FDTD record is approximately 5.604 ps. If the cavity field has not decayed sufficiently by the end of the run, the discrete Fourier transform can show truncation-related broadening or distortion.

### Wavelength sampling

The 0.5 nm sampling interval gives roughly 7.6–9.0 samples per FDTD FWHM. Sub-sample fitting is possible, but the raw polyline and fitted center are not equally precise. Denser spectral sampling should be included in convergence checks.

### Local line-shape approximation

A local Lorentzian is not identical to the complete Airy spectrum of a wavelength-dependent DBR cavity. This particularly affects the wings and free baseline.

### Different structural representation

TMM evaluates continuous nominal layer thicknesses, whereas FDTD uses a discretized Yee-grid structure. The two calculations are independent references, but they do not represent exactly the same discretization.

These are candidate sources, not experimentally separated causal contributions. Their individual effects require dedicated refinement studies.

## 7. What the Results Support

- TorchFDTD can reproduce multiple transmission resonances of the modeled multilayer FP cavity on the local GPU.
- All four FDTD resonances have corresponding analytical TMM peaks.
- The central resonance is close to the 1550 nm design target.
- The resonance spacing is nearly uniform in frequency over the scanned range.
- DBR reflection phase and group delay are essential to the actual multilayer response.

## 8. What the Results Do Not Support

- They are not laboratory measurements or demonstrated fabricated-device performance.
- They are not a reproduction of a specific published device or paper.
- They do not include material absorption, material dispersion, roughness, fabrication disorder, or thermal drift.
- They do not describe angled incidence, finite beams, waveguide coupling, or three-dimensional scattering.
- They do not establish a tightly bounded numerical uncertainty for Q because grid, time-window, and fitting-window convergence tests have not yet been completed.

## 9. Recommended Next Steps

| Study | Suggested change | Purpose |
| --- | --- | --- |
| Grid convergence | 20 → 10 → 5 nm | Test stability of center, FWHM, and Q |
| Time convergence | 5.6 → 11.2 → 22.4 ps | Detect truncation-related linewidth changes |
| Spectral sampling | Reduce the 0.5 nm interval | Test fit stability and raw peak resolution |
| Scan range | Extend beyond the first and last peaks | Reduce boundary effects on fitting windows |
| Cavity-length scan | Change L with fixed DBR mirrors | Verify mode-order and FSR trends |
| DBR-pair scan | Use 2, 3, and 4 pairs per mirror | Study reflectivity, linewidth, Q, and run time |
| Material model | Add measured dispersion and absorption | Estimate realistic peak and Q degradation |
| Dimensional extension | Finite beam or 3D waveguide cavity | Include diffraction, scattering, and coupling |

The highest-priority verification tasks are grid convergence and time-window convergence. Material and three-dimensional extensions become more meaningful after those numerical checks.

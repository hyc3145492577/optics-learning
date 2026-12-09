# Model and Analysis Method

## FDTD model

The simulation uses the finite-difference time-domain method on a Yee grid. Electric and magnetic fields are advanced in small time steps while the microring, bus waveguide, source, monitors, and CPML boundaries are represented numerically.

The material model uses a background index of 1.444 and a core index of 2.83. The grid is 24 nm and the simulation runs for 89219 steps. The current implementation uses CUDA and float32 field updates, with float64 spectrum accumulation.

## Source and monitors

A four-cycle Gaussian soft source centered at 1.55 um excites the bus waveguide. The input monitor is located at x = -6 um and the output monitor at x = +6 um. The spectrum covers 1.5-1.6 um with 401 wavelength points.

## Normalization

Two simulations are used to remove the source spectrum and straight-waveguide transmission from the result:

```text
T = output flux of the ring-plus-bus scene / output flux of the straight-bus scene
```

## Resonance fitting

Candidate dips are detected using `scipy.signal.find_peaks` with a prominence threshold of 0.03 and a transmission threshold of 0.95. Each candidate is fitted with:

```text
T = baseline - depth / (1 + ((wavelength - center) / (FWHM / 2))^2)
```

The Q factor is calculated as `Q = center / FWHM`. The extinction is calculated as `10 log10(baseline / (baseline - depth))`.

Candidates with FWHM outside 0.1-4 nm or depth below 0.08 are rejected as likely truncation artifacts. The free spectral range is calculated from adjacent accepted resonance centers.

## Suggested next steps

1. Repeat the simulation with progressively finer grids and longer time windows to check numerical convergence.
2. Sweep the ring-to-bus gap to study coupling depth and loaded Q.
3. Sweep the ring radius to compare FSR with the approximate relation `FSR = wavelength^2 / (2 pi R n_g)`.
4. Add material absorption, propagation loss, dispersion, and three-dimensional geometry for a more realistic device model.

# Theory and Numerical Formulation

## 1. Physical Picture

A Fabry–Pérot cavity consists of two partially transmitting mirrors separated by a cavity medium. Light makes repeated round trips inside the cavity. At each encounter with a mirror, part of the field is reflected and part is transmitted. The transmitted and reflected fields therefore contain contributions from many round trips.

The central question is phase: contributions interfere constructively when the complete round-trip phase is an integer multiple of `2π`. This produces transmission resonances and a standing-wave field inside the cavity.

## 2. Propagation Phase and Resonance Condition

Let `L` be the cavity length, `n` the cavity refractive index, and `λ` the vacuum wavelength. At normal incidence, the round-trip propagation phase is

\[
\delta = 2k_0 nL = \frac{4\pi nL}{\lambda},
\qquad k_0 = \frac{2\pi}{\lambda}.
\]

For real mirrors, propagation is not the only phase contribution. Write the mirror reflection coefficients as `r_j = |r_j| exp(i φ_r,j)`. The total round-trip phase is

\[
\Phi = \delta + \phi_{r,1} + \phi_{r,2}.
\]

The resonance condition is

\[
\Phi = 2\pi m,
\]

where `m` is a positive integer. For a symmetric cavity, `φ_r,1 = φ_r,2 = φ_r`, so `Φ = δ + 2φ_r`.

If the mirror reflection phases are neglected, the condition reduces to

\[
2nL = m\lambda_m.
\]

This project uses an air cavity with `L = 9.3 µm`. At `λ = 1.55 µm`, the bare-cavity expression gives `2L/λ = 12`, so the central design corresponds to the ideal twelfth longitudinal order.

## 3. Airy Transmission

For two identical lossless mirrors, let `R` be the intensity reflectivity of either mirror. Neglecting absorption and scattering, the symmetric-cavity Airy transmission can be written as

\[
T(\Phi) = \frac{1}{1 + F\sin^2(\Phi/2)},
\qquad
F = \frac{4R}{(1-R)^2}.
\]

Here `F` is the Airy coefficient, not the finesse. The phase in this expression is the total round-trip phase `Φ`, including mirror reflection phases. Across a broad wavelength range, both `R` and `φ_r` may vary with frequency.

At resonance, `Φ = 2πm` and the ideal lossless symmetric cavity reaches `T = 1`. Away from resonance, the multiple beams no longer add with the correct phase and transmission falls.

The phase FWHM of an isolated high-reflectivity resonance is approximately `2(1-R)/√R`. The finesse is defined by

\[
\mathcal F = \frac{\mathrm{FSR}}{\mathrm{FWHM}}.
\]

Its high-reflectivity approximation and an exact Airy-coefficient form are

\[
\mathcal F \simeq \frac{\pi\sqrt R}{1-R},
\qquad
\mathcal F = \frac{\pi}{2\arcsin(F^{-1/2})}.
\]

## 4. Free Spectral Range

For a bare cavity with fixed mirror phase, the longitudinal-mode spacing in frequency is

\[
\mathrm{FSR}_\nu = \frac{c}{2n_gL},
\qquad
n_g = n - \lambda\frac{dn}{d\lambda}.
\]

A local wavelength conversion gives

\[
|\mathrm{FSR}_\lambda| \simeq \frac{\lambda^2}{2n_gL}.
\]

For the geometric air cavity at 1550 nm, these expressions give approximately 16.1179 THz and 129.1667 nm. They are reference values, not predictions that include the DBR mirrors.

For an actual DBR cavity, the local mode spacing follows from the derivative of the total phase:

\[
\Delta\nu_m \simeq \frac{2\pi}{|d\Phi/d\nu|_{\nu_m}},
\qquad
|\Delta\lambda_m| \simeq \frac{\lambda_m^2}{c}\Delta\nu_m.
\]

Even nondispersive mirror materials can produce strong reflection-phase dispersion. DBR group delay therefore changes the absolute mode spacing and its residual nonuniformity. Frequency spacings are approximately constant only when the group index and DBR group delay are locally approximately constant. Wavelength spacings are generally not constant because `ν = c/λ` is nonlinear.

## 5. Quality Factor

The quality factor measures stored energy relative to energy loss per cycle. In terms of a narrow resonance linewidth,

\[
Q \equiv \frac{\nu_0}{\Delta\nu}
\simeq \frac{\lambda_0}{\Delta\lambda}.
\]

The wavelength expression is a narrow-line approximation, not a separate exact definition relating frequency and wavelength linewidths. For the linewidths in this project, the conversion error from this approximation is negligible at the reported precision.

Peak height and Q are different quantities. Peak transmission describes the resonant transmission condition; Q describes the linewidth. A higher peak does not by itself imply a higher Q.

## 6. Quarter-Wave DBR Mirrors

A distributed Bragg reflector alternates high- and low-index layers. At the design wavelength `λ_0`, quarter-wave optical thicknesses are

\[
d_H = \frac{\lambda_0}{4n_H},
\qquad
d_L = \frac{\lambda_0}{4n_L}.
\]

With `n_H = 3.48`, `n_L = 1.44`, and `λ_0 = 1550 nm`, the nominal thicknesses are

- `d_H = 111.350575 nm`;
- `d_L = 269.097222 nm`.

Each mirror contains two high/low pairs. The left mirror is ordered `H-L-H-L` from the input side toward the cavity. The right mirror uses the reverse order `L-H-L-H` from the cavity toward the output. The complete structure is symmetric.

A DBR has finite thickness, wavelength-dependent reflectivity, reflection-phase dispersion, and an effective penetration depth. These properties modify the resonance positions, linewidths, and free spectral range relative to an ideal zero-thickness mirror model.

## 7. FDTD Formulation

The finite-difference time-domain method advances Maxwell's curl equations on a Yee grid:

\[
\nabla\times\mathbf E = -\mu\frac{\partial\mathbf H}{\partial t},
\qquad
\nabla\times\mathbf H = \varepsilon\frac{\partial\mathbf E}{\partial t} + \mathbf J.
\]

This project uses a 2D Ez formulation. The geometry is uniform along y and the y boundaries are periodic. Under normal plane-wave incidence along x, the scene is equivalent to a one-dimensional multilayer problem, but it is still advanced by the full 2D FDTD solver.

CPML boundaries along x absorb outgoing waves. A broadband soft plane-wave source excites the structure, and a frequency-domain field monitor measures output flux. The same source and monitor are used in an empty reference scene:

\[
T_{\mathrm{FDTD}}(\lambda) =
\frac{\mathrm{Flux}_{\mathrm{cavity}}(\lambda)}
{\mathrm{Flux}_{\mathrm{reference}}(\lambda)}.
\]

## 8. Independent Transfer-Matrix Reference

For a normal-incidence lossless layer with index `n_j` and thickness `d_j`, define

\[
\delta_j = \frac{2\pi n_jd_j}{\lambda}
\]

and

\[
M_j =
\begin{bmatrix}
\cos\delta_j & i\sin\delta_j/n_j \\
i n_j\sin\delta_j & \cos\delta_j
\end{bmatrix}.
\]

The matrices are multiplied in incidence order: `M = M_1 M_2 ... M_N`. For incident and substrate indices `n_0` and `n_s`, the transmitted amplitude and intensity transmission are

\[
t = \frac{2n_0}
{n_0M_{11} + n_0n_sM_{12} + M_{21} + n_sM_{22}},
\qquad
T_{\mathrm{TMM}} = \frac{n_s}{n_0}|t|^2.
\]

TMM uses nominal continuous layer thicknesses. FDTD maps the geometry onto a finite Yee grid with staircase interfaces. The methods share the same nominal physical model but follow independent numerical paths, making them useful cross-checks rather than identical calculations.

## 9. Assumptions

The current model assumes lossless and nondispersive refractive indices, normal incidence, lateral periodicity, and no fabrication disorder. It does not include material absorption, roughness, finite-beam diffraction, angled incidence, temperature drift, or three-dimensional waveguide confinement.

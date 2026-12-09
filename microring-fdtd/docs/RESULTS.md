# Result Interpretation

## What the figure shows

The horizontal axis is wavelength in nanometers. The vertical axis is normalized through-port transmission. The blue curve is the simulated spectrum, and the red dashed lines mark the accepted resonance centers.

At a resonance, the through-port field is reduced by bus-ring coupling, cavity loss, and interference between the directly transmitted field and the field coupled back from the cavity.

## Resonance table

| Center (nm) | Q | FWHM (nm) | Extinction (dB) |
| --- | ---: | ---: | ---: |
| 1511.085 | 1198 | 1.261 | 1.48 |
| 1537.508 | 1961 | 0.784 | 2.33 |
| 1564.481 | 1174 | 1.333 | 3.03 |
| 1592.660 | 2812 | 0.566 | 0.88 |

The mean FSR is approximately 27.19 nm.

## Important observations

- The 1564.481 nm resonance has the deepest dip, but it does not have the highest Q.
- The 1592.660 nm resonance has the narrowest FWHM and therefore the highest Q in this data set.
- Dip depth alone does not determine Q or prove maximum energy storage in the cavity.
- Small oscillations around the baseline are not all separate resonances; finite-time truncation and numerical ripples must be considered.

## Validity and limitations

The agreement with the MEEP comparison protocol supports the correctness of the TorchFDTD setup and analysis pipeline. It does not turn the calculation into an experimental measurement.

This is a two-dimensional effective-index model. It omits full three-dimensional confinement, fabrication roughness, detailed material dispersion, and explicit material absorption. The reported Q values should therefore be treated as numerical learning results, not as demonstrated high-Q device performance.

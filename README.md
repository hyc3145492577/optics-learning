# Optics Learning

A collection of optics learning projects, reproducible simulations, analysis scripts, and result documentation.

## Projects

| Project | Description |
| --- | --- |
| [Microring FDTD](microring-fdtd/) | A GPU-accelerated two-dimensional microring resonator simulation with through-port transmission analysis, resonance fitting, Q-factor extraction, and FSR calculation. |
| [Fabry–Pérot Cavity FDTD](fp-cavity-fdtd/) | A CUDA Fabry–Pérot cavity with quarter-wave DBR mirrors, including full English theory, simulation workflow, source code, raw results, and independent TMM verification. |

## Repository structure

```text
optics-learning/
├── microring-fdtd/
└── fp-cavity-fdtd/
    ├── src/        # Simulation and analysis scripts
    ├── configs/    # Exported TorchFDTD project files
    ├── results/    # Raw data, figures, JSON, and CSV outputs
    └── docs/       # Theory, workflow, and result documentation
```

## Scope

These projects are numerical learning and validation exercises. They are not laboratory measurements, and their results should not be interpreted as experimentally demonstrated device performance.

## License

The original code and documentation in this repository are released under the MIT License. Third-party software and examples retain their respective licenses.

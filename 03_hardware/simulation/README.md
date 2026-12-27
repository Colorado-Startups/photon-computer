# Optical Simulation Starters (`pymeep`)

Open-source FDTD electromagnetic simulations for validating waveguide dispersion, coupling efficiency, and crosstalk before foundry tapeout.

```bash
# Stdlib parameter validation (CI default)
python3 03_hardware/simulation/waveguide_fdtd_starter.py --dry-run

# Full pymeep run (Linux x86-64/aarch64 Python 3.11 or cloud runner)
python3 03_hardware/simulation/waveguide_fdtd_starter.py --run-until 120
```

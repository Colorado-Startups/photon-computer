# Reliability and Error Control (`CH-05`)

Standard-library Python simulator and v0.1 architecture specification for bit-sliced digital-analog hybrid precision, spatial-wavelength pilot drift cancellation, and N+1 fault isolation.

## Files

| File | Purpose |
| --- | --- |
| [`CH05_reliability_spec.md`](CH05_reliability_spec.md) | Quantitative error budget, Three-Clock grounding, failover FSM, and simulation results |
| [`bit_sliced_error_sim.py`](bit_sliced_error_sim.py) | Reproducible Python 3.11+ stdlib simulator (zero external dependencies) |

## Quick checks

```bash
# Parameter validation
python3 03_hardware/reliability/bit_sliced_error_sim.py --dry-run

# Deterministic unit assertions (runs in CI on every PR)
python3 03_hardware/reliability/bit_sliced_error_sim.py --self-test

# Full material x temperature sweep (writes JSON + Markdown summary)
python3 03_hardware/reliability/bit_sliced_error_sim.py --sweep --out build/reliability
```

Dispatch the cloud artifact sweep via `.github/workflows/cloud-test.yml` using script name `sim-reliability`.

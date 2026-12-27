# Photonic IC Starters (`gdsfactory`)

Open, Git-diffable photonic integrated circuit layouts targeting `SiEPIC`/`openEBL`, academic shuttles, and (once operating) `QPIC, Inc. (QPICs)` in Arvada (`CH-10`).

## Files

| File | What it builds |
| --- | --- |
| `photon_core_cell.py` | 4-channel WDM MZI + microring weight bank + grating couplers (C-band `1550 nm` goal starter) |

## Quick checks

```bash
# Stdlib parameter validation (runs in CI on every PR)
python3 03_hardware/photonic_ic/photon_core_cell.py --dry-run

# Full GDSII + 3D GLB build (run in cloud or local gdsfactory env)
python3 03_hardware/photonic_ic/photon_core_cell.py --out build/
```

Heavy GDSII and 3D mesh builds stay off local laptops when possible; dispatch them via `.github/workflows/cloud-test.yml` (see `.github/cloud-test.json`).

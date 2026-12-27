#!/usr/bin/env python3
"""Starter FDTD optical waveguide simulation (pymeep).

Models a 1550 nm Si3N4 straight waveguide and directional-coupler geometry
for CH-02 (low-power switching) and CH-04 (optical bus coupling) checks.

Run stdlib validation (CI default):
  python3 03_hardware/simulation/waveguide_fdtd_starter.py --dry-run

Run simulation (cloud runner or Linux environment with pymeep installed):
  python3 03_hardware/simulation/waveguide_fdtd_starter.py --run-until 120
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class WaveguideSimParams:
    wavelength_um: float = 1.55
    core_index_si3n4: float = 2.00
    clad_index_sio2: float = 1.44
    core_width_um: float = 0.80
    coupler_gap_um: float = 0.30
    cell_x_um: float = 18.0
    cell_y_um: float = 6.0
    resolution_px_per_um: int = 20
    pml_um: float = 1.0

    def validate(self) -> list[str]:
        errs: list[str] = []
        if not (1.2 <= self.wavelength_um <= 2.0):
            errs.append(f"wavelength_um outside starter range (1.2..2.0): {self.wavelength_um}")
        if self.core_index_si3n4 <= self.clad_index_sio2:
            errs.append("core index must exceed cladding index for total internal reflection")
        if self.resolution_px_per_um < 10:
            errs.append("resolution_px_per_um < 10 under-resolves waveguide modes")
        return errs


def run_meep(params: WaveguideSimParams, run_until: float) -> dict[str, float]:
    import meep as mp  # imported lazily so --dry-run stays stdlib-only

    freq = 1.0 / params.wavelength_um
    cell = mp.Vector3(params.cell_x_um, params.cell_y_um, 0)
    core = mp.Medium(index=params.core_index_si3n4)
    clad = mp.Medium(index=params.clad_index_sio2)
    offset_y = (params.core_width_um + params.coupler_gap_um) / 2.0

    geometry = [
        mp.Block(mp.Vector3(mp.inf, params.core_width_um, mp.inf), center=mp.Vector3(0, offset_y), material=core),
        mp.Block(mp.Vector3(mp.inf, params.core_width_um, mp.inf), center=mp.Vector3(0, -offset_y), material=core),
    ]
    sources = [
        mp.Source(
            mp.GaussianSource(frequency=freq, fwidth=0.05 * freq),
            component=mp.Ez,
            center=mp.Vector3(-params.cell_x_um / 2.0 + params.pml_um + 1.0, offset_y),
            size=mp.Vector3(0, params.core_width_um * 2.0),
        )
    ]
    sim = mp.Simulation(
        cell_size=cell,
        boundary_layers=[mp.PML(params.pml_um)],
        geometry=geometry,
        sources=sources,
        resolution=params.resolution_px_per_um,
        default_material=clad,
    )
    sim.run(until=run_until)
    return {
        "wavelength_um": params.wavelength_um,
        "run_until": run_until,
        "resolution_px_per_um": float(params.resolution_px_per_um),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate or run starter pymeep waveguide simulation.")
    parser.add_argument("--dry-run", action="store_true", help="Validate parameters without pymeep.")
    parser.add_argument("--run-until", type=float, default=120.0, help="Meep simulation time units.")
    args = parser.parse_args()

    params = WaveguideSimParams()
    errs = params.validate()
    if errs:
        for e in errs:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    if args.dry_run:
        print(json.dumps({"status": "ok", "mode": "dry-run", "params": asdict(params)}, indent=2))
        return 0

    result = run_meep(params, args.run_until)
    print(json.dumps({"status": "ok", "mode": "sim", "result": result}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

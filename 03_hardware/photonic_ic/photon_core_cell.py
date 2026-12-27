#!/usr/bin/env python3
"""Starter Photon Core parametric photonic IC cell (gdsfactory).

Builds a 4-channel WDM Mach-Zehnder Interferometer (MZI) matrix cell paired
with a microring weight bank and C-band grating couplers, exporting GDSII and
a 3D GLB mesh when gdsfactory is installed.

Run locally with zero heavy dependencies to validate parameters:
  python3 03_hardware/photonic_ic/photon_core_cell.py --dry-run

Run full GDSII + GLB build (cloud runner or local gdsfactory env):
  python3 03_hardware/photonic_ic/photon_core_cell.py --out build/
"""

from __future__ import annotations

import argparse
import importlib.metadata
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class PhotonCoreSpec:
    name: str = "photon_core_wdm_4ch"
    channels: int = 4
    wavelength_nm: float = 1550.0
    channel_spacing_nm: float = 0.8
    waveguide_width_um: float = 0.50
    ring_radius_um: float = 10.0
    ring_gap_um: float = 0.20
    mzi_delta_length_um: float = 20.0
    pitch_y_um: float = 90.0
    layer_core: tuple[int, int] = (1, 0)

    def validate(self) -> list[str]:
        errs: list[str] = []
        if self.channels < 1 or self.channels > 64:
            errs.append(f"channels must be 1..64, got {self.channels}")
        if not (1260.0 <= self.wavelength_nm <= 1625.0):
            errs.append(f"wavelength_nm must sit in telecom bands (1260..1625), got {self.wavelength_nm}")
        if self.waveguide_width_um <= 0.1:
            errs.append("waveguide_width_um must be > 0.1 um")
        if self.ring_radius_um < 5.0:
            errs.append("ring_radius_um < 5.0 um risks severe bend loss")
        if self.ring_gap_um <= 0.05:
            errs.append("ring_gap_um must be > 0.05 um for standard foundry lithography")
        return errs


def build_gdsfactory_cell(spec: PhotonCoreSpec, out_dir: Path) -> dict[str, object]:
    import gdsfactory as gf  # imported lazily so --dry-run stays stdlib-only

    gf.gpdk.PDK.activate()
    gf_version = importlib.metadata.version("gdsfactory")

    out_dir.mkdir(parents=True, exist_ok=True)
    xs = gf.cross_section.strip(width=spec.waveguide_width_um, layer=spec.layer_core)
    c = gf.Component(spec.name)
    channel_bounds: list[tuple[float, float]] = []

    for idx in range(spec.channels):
        y_off = idx * spec.pitch_y_um
        mzi = c << gf.components.mzi(
            delta_length=spec.mzi_delta_length_um + idx * 2.5,
            cross_section=xs,
        )
        mzi.dmove((0.0, y_off))

        ring = c << gf.components.ring_single(
            gap=spec.ring_gap_um,
            radius=spec.ring_radius_um + idx * 0.15,
            cross_section=xs,
        )
        ring.dmove((mzi.dxmax + 20.0, y_off))

        gf.routing.route_single(
            c,
            port1=mzi.ports["o2"],
            port2=ring.ports["o1"],
            cross_section=xs,
        )

        gc_in = c << gf.components.grating_coupler_elliptical_trenches(cross_section=xs)
        gc_in.drotate(180)
        gc_in.dmove((mzi.dxmin - 40.0, y_off))
        gf.routing.route_single(c, port1=gc_in.ports["o1"], port2=mzi.ports["o1"], cross_section=xs)

        c.add_port(f"ch{idx}_out", port=ring.ports["o2"])
        ch_ymin = min(gc_in.dymin, mzi.dymin, ring.dymin)
        ch_ymax = max(gc_in.dymax, mzi.dymax, ring.dymax)
        channel_bounds.append((round(float(ch_ymin), 3), round(float(ch_ymax), 3)))

    expected_ports = [f"ch{idx}_out" for idx in range(spec.channels)]
    missing_ports = [name for name in expected_ports if name not in c.ports]
    if missing_ports:
        raise RuntimeError(f"missing expected output ports: {missing_ports}")

    overlaps: list[dict[str, object]] = []
    for idx in range(len(channel_bounds) - 1):
        prev_ymin, prev_ymax = channel_bounds[idx]
        next_ymin, next_ymax = channel_bounds[idx + 1]
        if prev_ymax >= next_ymin:
            overlaps.append(
                {
                    "channels": [idx, idx + 1],
                    "prev_y": [prev_ymin, prev_ymax],
                    "next_y": [next_ymin, next_ymax],
                    "overlap_um": round(prev_ymax - next_ymin, 3),
                }
            )

    gds_path = out_dir / f"{spec.name}.gds"
    c.write_gds(gds_path)
    gds_bytes = gds_path.stat().st_size
    if gds_bytes <= 0:
        raise RuntimeError(f"exported GDS file is empty: {gds_path}")

    outputs: dict[str, object] = {
        "gdsfactory_version": gf_version,
        "gds": str(gds_path),
        "gds_bytes": gds_bytes,
        "ports": expected_ports,
        "channel_y_bounds_um": channel_bounds,
        "channel_overlaps": overlaps,
        "overlap_count": len(overlaps),
    }
    try:
        scene = c.to_3d()
        glb_path = out_dir / f"{spec.name}.glb"
        scene.export(glb_path)
        outputs["glb"] = str(glb_path)
        outputs["glb_bytes"] = glb_path.stat().st_size
    except Exception as exc:
        outputs["glb_skipped"] = f"{type(exc).__name__}: {exc}"
    return outputs


def main() -> int:
    parser = argparse.ArgumentParser(description="Build starter Photon Core WDM MZI cell.")
    parser.add_argument("--dry-run", action="store_true", help="Validate parameters without gdsfactory.")
    parser.add_argument("--out", type=Path, default=Path("build"), help="Output directory for GDSII/GLB.")
    args = parser.parse_args()

    spec = PhotonCoreSpec()
    errs = spec.validate()
    if errs:
        for e in errs:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    if args.dry_run:
        print(json.dumps({"status": "ok", "mode": "dry-run", "spec": asdict(spec)}, indent=2))
        return 0

    outputs = build_gdsfactory_cell(spec, args.out)
    print(json.dumps({"status": "ok", "mode": "build", "outputs": outputs}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

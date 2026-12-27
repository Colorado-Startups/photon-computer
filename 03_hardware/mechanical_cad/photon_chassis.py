#!/usr/bin/env python3
"""Parametric mechanical CAD starter for Photon Computer (build123d).

Defines the shared modular Photon Core crystal blade and all four form-factor
enclosures: Personal Computer, Workstation, Stack (with vertical blind-mate
alignment dowels), and 2U Zero-Water Optical Rack sled.

All dimensions are millimeters and represent community v0.1 design goals.

Run stdlib validation (CI default):
  python3 03_hardware/mechanical_cad/photon_chassis.py --dry-run

Run STEP/STL export (cloud runner or local build123d env):
  python3 03_hardware/mechanical_cad/photon_chassis.py --out build/
"""

from __future__ import annotations

import argparse
import importlib.metadata
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class FormFactorDims:
    name: str
    width_mm: float
    depth_mm: float
    height_mm: float
    wall_mm: float
    core_slots: int
    passive_fin_count: int = 0
    vertical_alignment_pins: int = 0


CORE_BLADE = FormFactorDims(
    name="photon_core_blade",
    width_mm=120.0,
    depth_mm=65.0,
    height_mm=14.0,
    wall_mm=2.0,
    core_slots=1,
)

FORM_FACTORS: tuple[FormFactorDims, ...] = (
    FormFactorDims("personal_cube", 160.0, 160.0, 160.0, 4.0, 2, passive_fin_count=16),
    FormFactorDims("workstation", 220.0, 420.0, 440.0, 4.0, 16, passive_fin_count=24),
    FormFactorDims("stack_block", 240.0, 240.0, 96.0, 4.0, 8, passive_fin_count=12, vertical_alignment_pins=4),
    FormFactorDims("rack_2u_sled", 482.6, 600.0, 88.9, 3.0, 32, passive_fin_count=30),
)


def validate_specs() -> list[str]:
    errs: list[str] = []
    if CORE_BLADE.width_mm <= 2 * CORE_BLADE.wall_mm:
        errs.append("CORE_BLADE width too thin for walls")
    for ff in FORM_FACTORS:
        if ff.wall_mm <= 0.0:
            errs.append(f"{ff.name}: wall_mm must be > 0")
            continue
        inner_w = ff.width_mm - 2 * ff.wall_mm
        inner_d = ff.depth_mm - ff.wall_mm
        inner_h = ff.height_mm - 2 * ff.wall_mm
        if inner_w < CORE_BLADE.width_mm:
            errs.append(f"{ff.name}: inner width {inner_w} mm smaller than blade width {CORE_BLADE.width_mm} mm")
        if inner_d < CORE_BLADE.depth_mm:
            errs.append(f"{ff.name}: inner depth {inner_d} mm smaller than blade depth {CORE_BLADE.depth_mm} mm")
        if inner_h < CORE_BLADE.height_mm:
            errs.append(f"{ff.name}: inner height {inner_h} mm smaller than blade height {CORE_BLADE.height_mm} mm")
        if ff.core_slots < 1:
            errs.append(f"{ff.name}: must hold at least 1 core slot")
        if ff.name == "stack_block" and ff.vertical_alignment_pins < 2:
            errs.append("stack_block requires >= 2 vertical alignment pins for blind-mate optical pass-throughs")
    return errs


def build_cad(out_dir: Path) -> dict[str, object]:
    import build123d as bd  # imported lazily so --dry-run stays stdlib-only

    bd_version = importlib.metadata.version("build123d")
    out_dir.mkdir(parents=True, exist_ok=True)
    exported: list[str] = []
    solids: list[dict[str, object]] = []

    def _validate_and_export(name: str, part: object) -> None:
        if not bool(getattr(part, "is_valid", False)):
            raise RuntimeError(f"{name}: exported B-Rep solid is invalid")
        vol = float(getattr(part, "volume", 0.0))
        if vol <= 0.0:
            raise RuntimeError(f"{name}: exported B-Rep solid has non-positive volume ({vol})")
        step_path = out_dir / f"{name}.step"
        stl_path = out_dir / f"{name}.stl"
        bd.export_step(part, str(step_path))
        bd.export_stl(part, str(stl_path))
        if step_path.stat().st_size <= 0 or stl_path.stat().st_size <= 0:
            raise RuntimeError(f"{name}: exported STEP or STL file is empty")
        exported.extend([str(step_path), str(stl_path)])
        solids.append(
            {
                "name": name,
                "is_valid": True,
                "volume_mm3": round(vol, 2),
                "step_bytes": step_path.stat().st_size,
                "stl_bytes": stl_path.stat().st_size,
            }
        )

    with bd.BuildPart() as blade:
        bd.Box(CORE_BLADE.width_mm, CORE_BLADE.depth_mm, CORE_BLADE.height_mm)
        # Optical ferrule pocket on the back edge (CH-04 blind-mate bay)
        with bd.Locations((0.0, CORE_BLADE.depth_mm / 2.0 - 4.0, 0.0)):
            bd.Box(42.0, 8.0, 6.0, mode=bd.Mode.SUBTRACT)
    _validate_and_export(CORE_BLADE.name, blade.part)

    for ff in FORM_FACTORS:
        with bd.BuildPart() as shell:
            bd.Box(ff.width_mm, ff.depth_mm, ff.height_mm)
            # Subtract full depth shifted by -wall_mm so Y spans [-D/2 - t, D/2 - t],
            # leaving an exact wall_mm back wall and a clean open front bay.
            with bd.Locations((0.0, -ff.wall_mm, 0.0)):
                bd.Box(
                    ff.width_mm - 2 * ff.wall_mm,
                    ff.depth_mm,
                    ff.height_mm - 2 * ff.wall_mm,
                    mode=bd.Mode.SUBTRACT,
                )
            if ff.vertical_alignment_pins:
                dx = ff.width_mm / 2.0 - 18.0
                dy = ff.depth_mm / 2.0 - 18.0
                for sx in (-1.0, 1.0):
                    for sy in (-1.0, 1.0):
                        with bd.Locations((sx * dx, sy * dy, ff.height_mm / 2.0 + 3.0)):
                            bd.Cylinder(radius=4.0, height=6.0)
        _validate_and_export(ff.name, shell.part)

    return {"build123d_version": bd_version, "files": exported, "solids": solids}


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate or export parametric Photon Computer CAD.")
    parser.add_argument("--dry-run", action="store_true", help="Validate dimensions without build123d.")
    parser.add_argument("--out", type=Path, default=Path("build"), help="Output directory for STEP/STL.")
    args = parser.parse_args()

    errs = validate_specs()
    if errs:
        for e in errs:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    if args.dry_run:
        payload = {
            "status": "ok",
            "mode": "dry-run",
            "core_blade": asdict(CORE_BLADE),
            "form_factors": [asdict(ff) for ff in FORM_FACTORS],
        }
        print(json.dumps(payload, indent=2))
        return 0

    result = build_cad(args.out)
    print(json.dumps({"status": "ok", "mode": "build", **result}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Headless Blender scene generator for Photon Computer form factors.

Builds procedural anodized-navy (#001970, sRGB converted to linear RGB) open-frame
assemblies and refractive crystal blades with Alpenglow (#FF5A36), Laser Violet
(#7B5CFF), and Gold (#F2B233) optical paths for Personal Computer, Workstation,
Stack, and Rack form factors.

Run stdlib validation (CI default):
  python3 05_3d_vision/blender/generate_photon_scenes.py --dry-run

Run in headless Blender (cloud runner or local Blender 4.x):
  blender --background --python 05_3d_vision/blender/generate_photon_scenes.py -- --out build/
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PALETTE = {
    "navy_anodized": "#001970",
    "snowfield_ground": "#F6F7FB",
    "alpenglow_beam": "#FF5A36",
    "laser_violet_beam": "#7B5CFF",
    "gold_interconnect": "#F2B233",
}

# (scale_xyz_meters, blade_count, blade_thickness_meters)
SCENE_SPECS: dict[str, tuple[tuple[float, float, float], int, float]] = {
    "personal_cube": ((0.16, 0.16, 0.16), 2, 0.012),
    "workstation": ((0.22, 0.42, 0.44), 8, 0.012),
    "stack_block": ((0.24, 0.24, 0.096), 4, 0.008),
    "rack_2u_sled": ((0.4826, 0.60, 0.0889), 4, 0.006),
}


def srgb_to_linear(channel: float) -> float:
    if channel <= 0.04045:
        return channel / 12.92
    return ((channel + 0.055) / 1.055) ** 2.4


def hex_to_linear_rgba(hex_color: str) -> tuple[float, float, float, float]:
    h = hex_color.lstrip("#")
    return (
        srgb_to_linear(int(h[0:2], 16) / 255.0),
        srgb_to_linear(int(h[2:4], 16) / 255.0),
        srgb_to_linear(int(h[4:6], 16) / 255.0),
        1.0,
    )


def validate_scenes() -> list[str]:
    errs: list[str] = []
    for name, (scale, blades, thickness) in SCENE_SPECS.items():
        if blades < 1:
            errs.append(f"{name}: blades must be >= 1")
            continue
        usable_h = scale[2] - 0.024
        if blades > 1:
            pitch = usable_h / (blades - 1)
            if thickness >= pitch:
                errs.append(f"{name}: blade thickness {thickness} m >= pitch {pitch:.4f} m (interpenetration)")
        elif thickness >= usable_h:
            errs.append(f"{name}: blade thickness {thickness} m >= usable height {usable_h:.4f} m")
    return errs


def build_blender_scenes(out_dir: Path) -> list[str]:
    import bpy  # imported lazily so --dry-run stays stdlib-only

    out_dir.mkdir(parents=True, exist_ok=True)
    exported: list[str] = []

    def make_mat(name: str, hex_c: str, metallic: float = 0.0, rough: float = 0.25, emission: float = 0.0):
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        rgba = hex_to_linear_rgba(hex_c)
        bsdf.inputs["Base Color"].default_value = rgba
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = rough
        if emission > 0.0 and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = rgba
            bsdf.inputs["Emission Strength"].default_value = emission
        return mat

    for scene_name, (scale, blades, thickness) in SCENE_SPECS.items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        navy = make_mat("NavyAnodized", PALETTE["navy_anodized"], metallic=0.82, rough=0.32)
        beam = make_mat("AlpenglowBeam", PALETTE["alpenglow_beam"], emission=4.0)
        bus = make_mat("LaserVioletBus", PALETTE["laser_violet_beam"], emission=3.5)

        # Build an open-front U-frame (base plate, top rail, rear optical backplane)
        # so the glowing Photon Core blades stay clearly visible inside exported GLBs.
        wall = 0.008
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, wall / 2.0))
        base = bpy.context.active_object
        base.scale = (scale[0], scale[1], wall)
        base.data.materials.append(navy)

        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, scale[2] - wall / 2.0))
        top = bpy.context.active_object
        top.scale = (scale[0], scale[1], wall)
        top.data.materials.append(navy)

        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, scale[1] / 2.0 - wall / 2.0, scale[2] / 2.0))
        back = bpy.context.active_object
        back.scale = (scale[0], wall, scale[2])
        back.data.materials.append(navy)

        z_start = 0.012 + thickness / 2.0
        z_end = scale[2] - 0.012 - thickness / 2.0
        for idx in range(blades):
            t = 0.5 if blades == 1 else idx / (blades - 1)
            z = z_start + t * max(z_end - z_start, 0.0)
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, -0.005, z))
            blade = bpy.context.active_object
            blade.scale = (scale[0] * 0.72, scale[1] * 0.65, thickness)
            blade.data.materials.append(beam if idx % 2 == 0 else bus)

        glb_path = out_dir / f"{scene_name}.glb"
        bpy.ops.export_scene.gltf(filepath=str(glb_path), export_format="GLB")
        exported.append(str(glb_path))

    return exported


def main() -> int:
    raw_argv = sys.argv
    if "--" in raw_argv:
        raw_argv = raw_argv[raw_argv.index("--") + 1 :]
    else:
        raw_argv = raw_argv[1:]

    parser = argparse.ArgumentParser(description="Validate or export headless Blender Photon Computer scenes.")
    parser.add_argument("--dry-run", action="store_true", help="Validate palette, spacing, and scenes without Blender.")
    parser.add_argument("--out", type=Path, default=Path("build"), help="Output directory for GLB exports.")
    args = parser.parse_args(raw_argv)

    errs = validate_scenes()
    if errs:
        for e in errs:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    if args.dry_run:
        print(
            json.dumps(
                {
                    "status": "ok",
                    "mode": "dry-run",
                    "palette": PALETTE,
                    "linear_navy": hex_to_linear_rgba(PALETTE["navy_anodized"]),
                    "scenes": {k: {"scale_m": v[0], "blades": v[1], "thickness_m": v[2]} for k, v in SCENE_SPECS.items()},
                },
                indent=2,
            )
        )
        return 0

    exported = build_blender_scenes(args.out)
    print(json.dumps({"status": "ok", "mode": "build", "files": exported}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

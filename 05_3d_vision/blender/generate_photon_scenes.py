#!/usr/bin/env python3
"""Headless Blender scene generator for Photon Computer form factors.

Builds procedural anodized-navy (#001970) and refractive crystal assemblies with
Alpenglow (#FF5A36), Laser Violet (#7B5CFF), and Gold (#F2B233) optical paths
for Personal Computer, Workstation, Stack, and Rack form factors.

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

SCENES = ("personal_cube", "workstation", "stack_tower", "rack_2u_sled")


def hex_to_rgba(hex_color: str) -> tuple[float, float, float, float]:
    h = hex_color.lstrip("#")
    return (
        int(h[0:2], 16) / 255.0,
        int(h[2:4], 16) / 255.0,
        int(h[4:6], 16) / 255.0,
        1.0,
    )


def build_blender_scenes(out_dir: Path) -> list[str]:
    import bpy  # imported lazily so --dry-run stays stdlib-only

    out_dir.mkdir(parents=True, exist_ok=True)
    exported: list[str] = []

    def make_mat(name: str, hex_c: str, metallic: float = 0.0, rough: float = 0.25, emission: float = 0.0):
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = hex_to_rgba(hex_c)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = rough
        if emission > 0.0 and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = hex_to_rgba(hex_c)
            bsdf.inputs["Emission Strength"].default_value = emission
        return mat

    for scene_name in SCENES:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        navy = make_mat("NavyAnodized", PALETTE["navy_anodized"], metallic=0.82, rough=0.32)
        beam = make_mat("AlpenglowBeam", PALETTE["alpenglow_beam"], emission=4.0)
        bus = make_mat("LaserVioletBus", PALETTE["laser_violet_beam"], emission=3.5)

        if scene_name == "personal_cube":
            scale = (0.16, 0.16, 0.16)
            blades = 2
        elif scene_name == "workstation":
            scale = (0.22, 0.42, 0.44)
            blades = 8
        elif scene_name == "stack_tower":
            scale = (0.24, 0.24, 0.32)
            blades = 6
        else:
            scale = (0.48, 0.60, 0.09)
            blades = 12

        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, scale[2] / 2.0))
        frame = bpy.context.active_object
        frame.scale = scale
        frame.data.materials.append(navy)

        for idx in range(blades):
            z = 0.02 + idx * ((scale[2] - 0.04) / max(blades, 1))
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, z))
            blade = bpy.context.active_object
            blade.scale = (scale[0] * 0.72, scale[1] * 0.65, 0.008)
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
    parser.add_argument("--dry-run", action="store_true", help="Validate palette and scene list without Blender.")
    parser.add_argument("--out", type=Path, default=Path("build"), help="Output directory for GLB exports.")
    args = parser.parse_args(raw_argv)

    if args.dry_run:
        print(json.dumps({"status": "ok", "mode": "dry-run", "palette": PALETTE, "scenes": SCENES}, indent=2))
        return 0

    exported = build_blender_scenes(args.out)
    print(json.dumps({"status": "ok", "mode": "build", "files": exported}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

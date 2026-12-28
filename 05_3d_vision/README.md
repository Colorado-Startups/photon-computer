# 3D Vision Pipeline & Provenance

This folder tracks concept geometry, ray-traced scenes, and provenance metadata for the Photonic Computer form factors.

## Approved open-source community tools

| Tool | Purpose | License Compatibility |
| --- | --- | --- |
| **Blender** (`blender/generate_photon_scenes.py`) | Procedural crystal refraction, exploded views, GLB exports | CC0 1.0 outputs |
| **`build123d` / FreeCAD** (`03_hardware/mechanical_cad/`) | Parametric, Git-diffable mechanical CAD (STEP/STL/GLB) | CC0 1.0 outputs |
| **`gdsfactory`** (`03_hardware/photonic_ic/`) | Real photonic chip geometry exporting GDSII + 3D GLB | CC0 1.0 outputs |
| **Open-weight AI 3D** (`TRELLIS.2`, `Hunyuan3D`) | Community concept shells with explicit AI disclosure | Check model card allows CC0 redistribution |

## Note on Meshy Pro

Colorado Startups maintains a Meshy Pro subscription for brand artwork (`Colorado-Startups/brand` `art/LICENSES.md`). Per Meshy ToS 2.6 ("Brand art only"), required FIBO 2.0 input rules, and pending training opt-out confirmation, this repository uses **100% open procedural tooling (`Blender`, `build123d`, `gdsfactory`, `Three.js`)** for v1 (`$0` extra spend). Any future Meshy exploration waits for explicit ToS scope confirmation and completed opt-out verification.

## Provenance rule

Every new 3D or CAD asset must be logged in `05_3d_vision/provenance.json` with `asset`, `tool`, `license`, `ai_generated`, and `source_notes`. `04_tools/check_repo_integrity.py` validates this schema in CI.

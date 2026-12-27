# 3D and CAD Pipeline

| Layer | Tool | Repo Folder |
| --- | --- | --- |
| **Photonic IC layout** | `gdsfactory` | `03_hardware/photonic_ic/` |
| **Parametric mechanical CAD** | `build123d` | `03_hardware/mechanical_cad/` |
| **FDTD wave simulation** | `pymeep` | `03_hardware/simulation/` |
| **Procedural PBR & GLB** | Blender Python (`#001970`, sRGB converted to linear RGB) | `05_3d_vision/blender/` |
| **Interactive browser explorer** | Vendored Three.js `0.170.0` (MIT) | `viewer/` |

Every 3D or CAD asset must be logged in `05_3d_vision/provenance.json` with `asset`, `tool`, `license`, `ai_generated`, and `source_notes`.

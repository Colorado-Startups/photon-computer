# Contributing to Photon Computer

Thank you for helping build an open, honest, community-designed photonic computer. Everyone follows the [Code of Conduct](CODE_OF_CONDUCT.md).

```mermaid
flowchart LR
  FORK["Fork & branch from main<br/>enable .githooks + commit -s"] --> LOCAL["Fast local checks<br/>voice_lint · integrity · hooks"]
  LOCAL --> PR["Pull Request<br/>CI + pinned-SHA review"]
  PR --> MERGE["Squash merge to main<br/>Pages & Wiki auto-update"]
```

## Ways to contribute

| Track | Folder | What helps most |
| --- | --- | --- |
| **Physics and metrology** | `01_vision/`, `02_challenges/` | Verify lab breakthroughs, sharpen equations, add citations with dates |
| **Photonic IC design** | `03_hardware/photonic_ic/` | Improve `gdsfactory` cells, waveguide routing, couplers, and PDK compatibility |
| **Mechanical CAD** | `03_hardware/mechanical_cad/` | Refine `build123d` Photon Core blade, Personal, Workstation, Stack, and Rack enclosures |
| **Optical simulation** | `03_hardware/simulation/` | Extend `pymeep` FDTD scripts for loss, crosstalk, and dispersion checks |
| **3D vision and web viewer** | `05_3d_vision/`, `viewer/` | Blender procedural optics, open-weight 3D assets (`PROVENANCE` required), Three.js explorer UX and accessibility |
| **Fact checks and tooling** | `04_tools/`, `.github/` | Catch stale claims, improve CI checks, tighten provenance validation |

## Work tracking rules

- **Feature or improvement mini-plans:** track on the Photon Computer org Project Board (`Ideas`, `Next`, `Doing`, `Done`).
- **Bugs, fact corrections, and quick fixes:** open a GitHub Issue using one of the structured forms in `.github/ISSUE_TEMPLATE/`.
- **Architecture ideas, research papers, and 3D showcases:** post in [GitHub Discussions](https://github.com/Colorado-Startups/photon-computer/discussions).

## Open-source 3D and AI-disclosure policy

- Every submitted 3D model, CAD assembly, or photonic layout must be compatible with **CC0 1.0** (`LICENSING.md`).
- Record every asset in `05_3d_vision/provenance.json` with `asset`, `tool`, `license`, `ai_generated`, and `source_notes`.
- Open CAD and 3D tools (`build123d`, `FreeCAD`, `gdsfactory`, `Blender`) and open-weight AI 3D models (`TRELLIS.2`, `Hunyuan3D`) are welcome when their license permits CC0 redistribution and AI generation is explicitly disclosed.

## Submitting a pull request

1. Fork and branch from `main` using a prefix (`vision/`, `challenge/`, `pic/`, `cad/`, `sim/`, `viewer/`, `tooling/`, `fix/`).
2. Enable local hooks once per clone:

   ```bash
   git config core.hooksPath .githooks
   ```

3. Run local checks:

   ```bash
   python3 04_tools/voice_lint.py --self-test
   python3 04_tools/check_repo_integrity.py --self-test
   python3 04_tools/check_repo_integrity.py
   ```

4. Sign off every commit (`git commit -s`) to certify the [Developer Certificate of Origin](https://developercertificate.org/).
5. Open a pull request. Complete the PR checklist honestly.

## Honesty rules

1. Zero em dashes and zero spaced en dashes.
2. Attribute every figure to a verified source, or label it a goal or horizon target.
3. Keep Clock 1 (operating today, 2026), Clock 2 (piloting or standing up, 2026 to 2028), and Clock 3 (5 to 20 year horizon) strictly apart.
4. Keep `#001970` as the darkest ink floor in `viewer/` and rendered docs.

## Licensing

Contributions enter under **CC0 1.0** for docs, specs, CAD, 3D, and photonic layouts, and **CC0 1.0 OR 0BSD** for code. See [LICENSING.md](LICENSING.md) for third-party exceptions.

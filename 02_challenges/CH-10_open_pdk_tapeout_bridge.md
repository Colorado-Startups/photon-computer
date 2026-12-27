# CH-10: Open Foundry PDK Tapeout Bridge

## Problem Statement
Community chip designs stay drawings unless there is a clear, repeatable path from GitHub pull request to real glass-and-silicon wafers.

## Current State
Clock 1/2. Open tools exist today: `gdsfactory` (50+ PDKs supported across open and commercial ecosystems) and UBC's `SiEPIC` / `openEBL` open-access remote silicon photonics workflow. Locally, `QPIC, Inc. (QPICs)` is standing up a turnkey PIC fab at Quantum Commons in Arvada targeting $\text{Si}_3\text{N}_4$, TFLN, and $\text{BaTiO}_3$ (not yet announced operating at scale as of `2026-12-27`).

## Target Goal
Clock 1/2 goal: automated cloud CI validation (`gdsfactory` DRC, bounding box, port alignment, GDSII + 3D GLB export) so any merged community cell is tapeout-ready for `openEBL`, academic shuttles, or QPICs Arvada once online.

## How to Contribute
- Improve `03_hardware/photonic_ic/photon_core_cell.py` with clean port definitions and DRC checks.
- Wire a cloud-run `gdsfactory` artifact build into `.github/cloud-test.json`.

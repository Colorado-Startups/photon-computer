# CH-04: Dust-Tolerant Blind-Mate Expanded-Beam Optical Bus

## Problem Statement
Standard single-mode fiber ferrules require sub-micron alignment and hate dust. A consumer Personal Computer, swappable Workstation blade, interlocking vertical **Stack**, or hot-plug **Rack** cannot ask users to clean and splice delicate glass fibers every time they upgrade a core.

## Current State
Clock 2. Major switch vendors roadmapped co-packaged optics chassis with blind-mate optical backplane connectors for 2026 deployments. Expanding the optical beam diameter with microlenses relaxes lateral misalignment and dust sensitivity at the cost of higher coupling optics complexity.

## Target Goal
Clock 2/3 goal: an open CC0 mechanical and optical ferrule specification supporting `>= 16` bidirectional optical lanes per Photon Core blade and vertical Stack pass-throughs, surviving `>= 1,000` blind-mate insertions without manual cleaning.

## How to Contribute
- Refine alignment pins, spring compliance, and protective shutter geometry in `03_hardware/mechanical_cad/photon_chassis.py`.
- Model expanded-beam insertion loss under lateral and angular tilt in `03_hardware/simulation/`.

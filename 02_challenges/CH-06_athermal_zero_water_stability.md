# CH-06: Zero-Water Athermal Waveguide Stability

## Problem Statement
Silicon photonic waveguides shift resonance rapidly as temperature changes. Data centers compensate with active micro-heaters and heavy chilled water cooling, which erase the energy and water savings promised by optical computing.

## Current State
Clock 2/3. Negative thermo-optic cladding polymers, silicon nitride's lower thermo-optic coefficient compared to silicon, and balanced interferometer arms reduce drift. Complete passive stability across wide dry-ambient rack swings (`15 C` to `45 C` goal range) remains open.

## Target Goal
Clock 2/3 goal: zero-water passive fin cooling across Personal, Workstation, Stack, and Rack form factors, holding wavelength resonance within target bounds without continuous thermal-heater draw.

## How to Contribute
- Compare $\text{Si}_3\text{N}_4$, TFLN, and athermal cladding stacks using published thermo-optic coefficients.
- Improve anodized aluminum fin airflow geometry in `03_hardware/mechanical_cad/`.

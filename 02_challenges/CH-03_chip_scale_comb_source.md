# CH-03: Chip-Scale Frequency-Comb Light Engine

## Problem Statement
A Photonic Computer gains massive parallelism by sending dozens or hundreds of distinct colors (wavelength-division multiplexing) down the same waveguide. Turning a bulky lab laser bench into a swappable, low-power, reliable cartridge source is a core hurdle.

## Current State
Clock 1/2. NIST Boulder and JILA demonstrated chip-scale optical lattice clocks and Kerr microresonator frequency combs on ultralow-loss $\text{Si}_3\text{N}_4$ and $\text{Ta}_2\text{O}_5$ (roughly one-thousandth the size of lab prototypes, per `nist.gov/noac`). Wall-plug laser efficiency and turnkey thermal locking remain key engineering gaps.

## Target Goal
Clock 2/3 goal: a replaceable, room-temperature, N+1 redundant microcomb cartridge delivering 64+ stable C-band or O-band wavelength lines inside a single Photon Core bay.

## How to Contribute
- Model comb line spacing, free spectral range, and dispersion engineering in `03_hardware/photonic_ic/`.
- Propose mechanical and optical bayonet mounts compatible with `CH-04`.

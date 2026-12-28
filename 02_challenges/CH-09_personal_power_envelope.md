# CH-09: Sub-15 W Personal Computer Power Envelope

## Problem Statement
Even if a photonic die computes at femtojoules per operation, wall-plug laser inefficiency, thermoelectric coolers, DAC/ADC converters, and host electronics can easily blow past a silent desktop power budget.

## Current State
Clock 2/3. Commercial optical pilots sit inside server chassis with PCIe cards and x86 hosts (Q.ANT NPU 2 at LRZ, March 2026). No general-purpose silent desktop photonic computer ships today.

## Target Goal
Clock 3 horizon goal: a complete end-to-end wall-plug power budget under `15 W` for a 1-core Personal Photonic Computer (laser + photonic die + memory bridge + control + I/O) running silently on passive cooling.

## How to Contribute
- Maintain a transparent spreadsheet/JSON power budget listing every watt from wall plug to photon.
- Identify which electronic subsystems dominate conversion loss and prioritize them in `CH-01`, `CH-02`, and `CH-03`.

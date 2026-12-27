# CH-02: Picowatt All-Optical Nonlinearity and Logic Gates

## Problem Statement
Linear matrix math is easy in light because waves add and interfere freely. Nonlinear activations (ReLU, sigmoid) and digital logic require photons to affect other photons, which usually demands high laser power or repeated optical-to-electronic round trips.

## Current State
Clock 2/3. MIT and NTT Research demonstrated integrated nonlinear optical function units (NOFUs) combining optics and electronics for `<0.5 ns` DNN inference (*Nature*, Dec 2024). Resonant TFLN structures achieved optical nonlinearity at picowatt input powers (*ACS Photonics*, 2026), though packaging and cascading remain unsolved at scale.

## Target Goal
Clock 3 horizon goal: cascadable, room-temperature nonlinear optical gates operating at sub-nanowatt switching power with clean signal regeneration across 100+ chained layers.

## How to Contribute
- Contribute `pymeep` FDTD models of resonant microcavities or TFLN nonlinear waveguides.
- Document cascadability limits, insertion loss, and noise accumulation across deep optical stacks.

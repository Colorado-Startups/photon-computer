# CH-07: Open Photonic Compiler, Optical Graph IR, and ISA

## Problem Statement
Software cannot easily target light hardware today. Developers need a clean intermediate representation that automatically splits workloads between parallel photonic matrix units, nonlinear gates, memory bridges, and electronic control CPUs.

## Current State
Clock 2/3. Most photonic processors ship with closed, vendor-specific SDKs tailored to narrow matrix kernels. No widely adopted open photonic ISA connects PyTorch/JAX/scientific graphs to reconfigurable MZI meshes or diffractive layers.

## Target Goal
Clock 2/3 goal: an open-source, CC0-licensed compiler IR that maps linear algebra and physics graphs onto parameterized Photon Core topologies while budgeting precision (`CH-05`) and O-E-O conversion penalties.

## How to Contribute
- Propose an MLIR/JSON-based optical graph IR schema in Discussions.
- Write a toy compiler pass mapping a small 4x4 matrix multiply onto our `gdsfactory` MZI cell parameters.

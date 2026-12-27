# Photon Computer Architecture

**One modular optical cartridge (`Photon Core`) scaling from a silent desk cube to a zero-water data center rack.**

This specification defines the community reference architecture for `Colorado-Startups/photon-computer`. Target numbers below are **horizon design goals** (Clock 3, 2031 to 2046) unless attributed to a published 2024 to 2026 source in [`research_atlas.md`](research_atlas.md).

```mermaid
flowchart TB
  subgraph CORE["Modular Photon Core Blade (120 x 65 x 14 mm Goal Envelope)"]
    CLK["1. Comb Laser & Optical Clock<br/>Si3N4 microcomb · WDM multi-color source"]
    DIE["2. Photonic Compute Die<br/>TFLN + SiN MZI / diffractive lattice"]
    MEM["3. Optical Memory & Bridge<br/>HBM bridge today · TFLN memristors horizon"]
    ERR["4. Reliability & Error Control<br/>Bit-sliced precision · athermal trim"]
    BUS["5. Blind-Mate Expanded-Beam Bus<br/>Dust-tolerant optical ferrule bay"]
    CLK --> DIE --> MEM --> ERR --> BUS
  end

  CORE --> F1["Personal Computer<br/>1 to 2 cores · sub-15 W goal"]
  CORE --> F2["Workstation<br/>8 to 16 cores · crystal blade bay"]
  CORE --> F3["Stack<br/>Modular interlocking optical tower"]
  CORE --> F4["Rack<br/>128+ cores · zero-water dry cooling"]
```

## The shared building block: Photon Core

Every form factor plugs into the same open mechanical and optical cartridge interface. Upgrading a community-designed chiplet or memory crystal upgrades all four machines at once.

| Subsystem | Role | Clock 1/2 Baseline (2026) | Clock 3 Horizon Goal (2031 to 2046) | Related Challenge |
| --- | --- | --- | --- | --- |
| **Comb laser and clock** | Generates dozens to hundreds of coherent wavelengths on one waveguide | Lab microcombs on $\text{Si}_3\text{N}_4$ and $\text{Ta}_2\text{O}_5$ (NIST Boulder / JILA) | Pluggable, room-temperature, N+1 redundant comb cartridge | `CH-03` |
| **Photonic compute die** | Runs parallel matrix math and nonlinear activations in light | Foundry optical DNN in `<0.5 ns` with NOFUs (MIT/NTT, *Nature* Dec 2024); Q.ANT TFLN NPU 2 pilot at LRZ (March 2026) | 3D volumetric diffractive and interferometer lattices | `CH-02`, `CH-08` |
| **Memory and hybrid bridge** | Stores model weights and working state without electronic round-trip walls | Electronic HBM + RAM (hybrid architecture) | Non-volatile TFLN all-optical memristors, PCM, or volumetric crystal storage | `CH-01` |
| **Reliability controller** | Guarantees repeatable numerical precision and fault tolerance | Digital recombination around analog optical slices | Autonomous spatial-wavelength error control and drift-free calibration | `CH-05`, `CH-06` |
| **Blind-mate optical bus** | Connects blades and stacked modules without manual fiber splicing | First-generation CPO blind-mate chassis connectors (2026) | Dust-tolerant expanded-beam multi-terabit cartridge and vertical Stack bus | `CH-04` |
| **Compiler and host control** | Schedules workloads across photonic cores and electronic control | Custom lab drivers | Open optical graph IR and portable photonic ISA | `CH-07` |

## Four form factors

All power, thermal, and core-count figures below are **community design goals**, not shipping products.

| Form Factor | Core Count (Goal) | Power Envelope (Goal) | Cooling Strategy (Goal) | Primary Use Case |
| --- | --- | --- | --- | --- |
| **Personal Computer** | 1 to 2 Photon Cores | Under `15 W` wall-plug | Silent passive anodized fins | Local personal AI, coding, 3D creativity, private edge compute |
| **Workstation** | 8 to 16 Photon Cores | `75 W` to `180 W` | Quiet low-RPM dry airflow | Frontier local models, physics simulation, chip/CAD design, labs |
| **Stack** | 4 to 64 Cores across interlocking blocks | `120 W` to `800 W` | Integrated vertical chimney + dry fins | Modular studio or university lab cluster; snap on new tiers vertically with zero patch cables |
| **Rack** | 128+ Photon Cores per 2U/4U sled group | Fraction of equivalent copper/GPU racks (target goal) | Zero-water dry ambient cooling | Data centers paired with Front Range solar and clean power (`NLR`, formerly `NREL`) |

### Personal Computer (desk cube)
A quiet, compact desk cube built around a single swappable Photon Core bay (with room for a second core). Passive aluminum fins anodized in `#001970` navy frame a clear refractive window showcasing the optical bus.

### Workstation (modular blade chassis)
An accessible front-loading tower carrying 8 to 16 crystal-framed Photon Core blades on a shared blind-mate optical backplane. Built for researchers, indie studios, and hardware teams running simulation, media generation, and multi-agent workflows locally.

### Stack (interlocking vertical optical tower)
The signature community form factor between a Workstation and a Rack. Each block carries alignment dowels and **vertical expanded-beam blind-mate optical pass-throughs** on its top and bottom faces. Adding compute means setting another tier onto the Stack; light travels vertically across tiers with zero external patch cables.

### Rack (zero-water optical fabric)
A 19-inch rack architecture using 2U hot-swappable optical sleds wired to a CERN-inspired radiation-hardened, terabit-class optical backplane. Lower resistive heat aims to eliminate evaporative cooling water, matching arid Front Range climates.

## Extreme reliability architecture

Speed and energy savings mean little without rock-solid repeatability. Because analog optical waves drift with temperature, fabrication tolerances, and detector noise, reliability is a first-class architectural layer rather than an afterthought:

1. **Bit-sliced digital-analog hybrid precision.** Photonic engines compute low-dynamic-range slice products while digital control recombines them into full-precision results (*PhotoniX Synergy*, 2026).
2. **Spatial-wavelength error control.** Redundant wavelength channels detect and suppress crosstalk and fabrication variance (*Advanced Science*, 2026).
3. **Athermal waveguide design.** Balancing thermo-optic coefficients across material stacks keeps microring and MZI phases locked without energy-hungry heaters (`CH-06`).
4. **Hot-swappable N+1 comb lasers.** Redundant optical sources isolate laser aging from compute dies, letting operators swap a light engine without shutting down a Stack or Rack.
5. **Expanded-beam blind-mate optics.** Widening the beam diameter across connector gaps reduces dust sensitivity and mechanical alignment wear across thousands of insertions (`CH-04`).

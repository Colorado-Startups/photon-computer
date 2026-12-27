# Three-Clock Roadmap

Credibility is Photon Mountain's strongest asset. We never blur what runs today with what is piloting now or what belongs on the horizon.

```mermaid
flowchart LR
  C1["Clock 1: Operating Today (2026)<br/>Fiber links · NIST BMF ISO-5<br/>gdsfactory · SiEPIC · Meep · build123d"] --> C2["Clock 2: Piloting / Standing Up (2026-2028)<br/>CPO production (Nvidia 2026)<br/>Q.ANT at LRZ · QPICs Arvada fab<br/>NTT PEC-2 to PEC-3"]
  C2 --> C3["Clock 3: Horizon (2031-2046)<br/>Optical RAM · Picowatt gates<br/>3D volumetric lattices · Sub-15 W Personal<br/>Stack & Zero-Water Rack goals"]
```

| Clock | Timeframe | What Is True | Key Proof / Milestone |
| --- | --- | --- | --- |
| **Clock 1: Operating today** | `2026` | Optical fiber links move data-center traffic. NIST Boulder operates its 18,000 sq ft ISO class 5 Microfabrication Facility (per `nist.gov/pml/bmf`). Open tools (`gdsfactory`, `SiEPIC`/`openEBL`, `Meep`, `build123d`, Blender, Three.js) run today. | This repository's starter CAD/PIC code, interactive 3D viewer, and open challenge board. |
| **Clock 2: Piloting or standing up** | `2026` to `2028` | Co-packaged optics production was announced in 2026 (Nvidia release, `2026-05-31`). Q.ANT's TFLN NPU 2 piloted alongside CPUs/GPUs at LRZ in March 2026. `QPIC, Inc. (QPICs)` is standing up its first turnkey PIC fab at the Quantum Commons in Arvada (not yet announced operating at scale as of `2026-12-27`). NTT's PEC roadmap advances from board-level (`PEC-2`) toward package-level (`PEC-3`, ~2028 goal). | First community-designed open PDK test chips fabricated through `openEBL` or QPICs Arvada; validated blind-mate Stack connector prototype. |
| **Clock 3a: 5-year horizon** | `~2031` | Die-to-die optical chiplets (`NTT PEC-4` trajectory ~2032 goal). Hybrid TFLN + $\text{Si}_3\text{N}_4$ photonic workstations paired with electronic HBM memory. NTT IOWN 2030 goals: `100x` power efficiency, `125x` capacity, `1/200th` end-to-end latency (vendor targets). | Working open-source Workstation and Stack optical-backplane demonstrator. |
| **Clock 3b: 10 to 20-year horizon** | `2036` to `2046` | Non-volatile all-optical memory (TFLN memristors / volumetric crystal lattices), picowatt all-optical nonlinear gates, 3D volumetric photonic compute arrays, and sub-15 W Personal Photon Computers (all open research goals). | Complete open hardware spec for Personal, Workstation, Stack, and Zero-Water Rack Photon Computers. |

## Standing honesty rules

- **Augment before replace.** Today's photonics wins first at the interconnect and matrix-math accelerator layers. Control CPUs and bulk memory remain electronic until `CH-01`, `CH-02`, and `CH-07` unlock native optical alternatives.
- **Vendor numbers stay attributed.** Nvidia's `5x` switch power-efficiency claim, Q.ANT's `30x` photonic-circuit target, and Tsinghua/SJTU's `>100x` LightGen benchmark are specific workload measurements or targets, not universal laws.
- **Arvada fab stays accurate.** Until an opening announcement is published, describe `QPIC, Inc. (QPICs)` in Arvada as standing up or planned, never operating at scale.

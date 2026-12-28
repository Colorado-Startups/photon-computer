# Grand Challenges (`CH-01` to `CH-10`)

Ten open physics and engineering walls separating today's photonic interconnects from our 5, 10, and 20 year Photonic Computer vision. Each file defines the problem, current 2026 baseline, horizon goal, and how anyone can contribute.

```mermaid
flowchart LR
  CH03["CH-03<br/>Comb Source"] --> CH08["CH-08<br/>3D Volumetric"]
  CH01["CH-01<br/>Optical RAM"] --> CH07["CH-07<br/>Compiler & ISA"]
  CH02["CH-02<br/>Picowatt Gates"] --> CH08
  CH04["CH-04<br/>Blind-Mate Bus"] --> CH08
  CH05["CH-05<br/>Reliability & Precision"] --> CH07
  CH06["CH-06<br/>Athermal Stability"] --> CH05
  CH06 --> CH09["CH-09<br/>Sub-15W Personal"]
  CH10["CH-10<br/>Open PDK Bridge"] --> CH03
```

| ID | Challenge | Horizon Clock | Track |
| --- | --- | --- | --- |
| [`CH-01`](CH-01_optical_ram.md) | Non-volatile all-optical memory (optical RAM) | Clock 3 | Physics / Materials |
| [`CH-02`](CH-02_picowatt_nonlinearity.md) | Picowatt all-optical nonlinearity and logic gates | Clock 3 | Physics / Nonlinear Optics |
| [`CH-03`](CH-03_chip_scale_comb_source.md) | Room-temperature pluggable frequency-comb light engine | Clock 2/3 | Photonics / NIST-JILA inspired |
| [`CH-04`](CH-04_blind_mate_optical_bus.md) | Dust-tolerant blind-mate expanded-beam optical backplane | Clock 2/3 | Mechanical CAD / Interconnect |
| [`CH-05`](CH-05_reliability_and_precision.md) | Bit-sliced precision, error control, and fault tolerance | Clock 2/3 | Reliability / Architecture |
| [`CH-06`](CH-06_athermal_zero_water_stability.md) | Zero-water athermal waveguide stability | Clock 2/3 | Thermal / Materials |
| [`CH-07`](CH-07_photonic_compiler_isa.md) | Open photonic compiler, optical graph IR, and ISA | Clock 2/3 | Software / Systems |
| [`CH-08`](CH-08_volumetric_3d_optics.md) | 3D volumetric and diffractive optical compute lattices | Clock 3 | Packaging / Optics |
| [`CH-09`](CH-09_personal_power_envelope.md) | Sub-15 W Personal Computer wall-plug laser and control budget | Clock 3 | Systems / Power |
| [`CH-10`](CH-10_open_pdk_tapeout_bridge.md) | Open PDK tapeout bridge (`gdsfactory` to `openEBL` / QPICs) | Clock 1/2 | Photonic IC / CI |

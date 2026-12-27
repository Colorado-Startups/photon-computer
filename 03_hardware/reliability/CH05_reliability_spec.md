# CH-05 Reliability Specification: Bit-Sliced Precision and Error Control

**Version `0.1` community spec for deterministic error bounds, drift cancellation, and N+1 fault isolation across Photon Computer form factors.**

This specification pairs with the zero-dependency Python simulator [`bit_sliced_error_sim.py`](bit_sliced_error_sim.py). All numeric parameters not attributed to a published source are explicitly marked as **simulation assumptions** or **Clock 2/3 design goals**.

```mermaid
flowchart LR
  IN["12-bit Signed Vector<br/>(FP16-equiv significand)"] --> SLICE["Bit-Slice Split<br/>b=1 slices, tile K=8"]
  SLICE --> WDM["WDM Photonic Array<br/>Si3N4 / TFLN MZIs"]
  PILOT["Pilot Reference Lane<br/>Common-mode drift tracker"] --> CAL["Live Gain/Phase Trim<br/>92% suppression assumption"]
  WDM --> PD["Differential PD +<br/>6-bit Slice ADC"]
  PD --> CAL
  CAL --> THRESH["Integer Rounding<br/>±0.5 LSB decision gate"]
  THRESH --> PARITY["WDM Parity Check<br/>4 data lanes + 1 sum lane"]
  PARITY --> RECOMB["Digital Shift-and-Add<br/>Exact integer recovery"]
  PARITY -->|Fault >= 3 cycles| FAIL["N+1 Failover FSM<br/>Isolate bad lane/core"]
```

## Three-Clock grounding

| Layer | Clock | Verified Basis or Goal Status | Source / Attribution |
| --- | --- | --- | --- |
| **Analog converter baseline** | Clock 2 (pilot) | Q.ANT NPU 2 piloted at LRZ (March 2026) used 16-bit digital-analog conversion at a 2 GHz clock and noted photodetector noise limits | `supercomputing.news` (Nov 2026), cited in [`research_atlas.md`](../../01_vision/research_atlas.md) |
| **Hybrid optoelectronic compute framing** | Clock 2/3 | Review of high-performance optoelectronic chips covering precision, noise scaling, and bit-sliced hybrid architectures | Zhou et al., *PhotoniX Synergy* (Sept 2026), DOI `10.1007/s44519-026-00008-4` |
| **Spatial-wavelength error control** | Clock 2/3 | Silicon photonic analog computing architecture combining WDM multiplexing with real-time error monitoring and control | Zhu et al., *Advanced Science* (2026), DOI `10.1002/advs.202515689` |
| **Simulator defaults & FSM** | Goal / assumption | Deterministic Python model (`bit_width=12`, `slice_bits=1`, `tile_len=8`, `snr_db=40.0`, `crosstalk_db=-26.0`, `pilot_suppression=0.92`) | Community `v0.1` simulation assumption (`bit_sliced_error_sim.py`) |

## Quantitative error budget (per slice readout)

To achieve near-zero slice decision errors across `256` trials of `242` differential slice readouts (`61,952` decisions), combined residual error must stay well inside the `±0.5 LSB` integer rounding boundary. For `b = 1` bit slices and tile length `K = 8`, maximum partial product magnitude is `M_max = K * (2^b - 1)^2 = 8`, giving `9` discrete integer levels (under `3.2` bits of native slice dynamic range).

| Error Term | Model Expression | Default Parameter (Assumption) | Effect at `M_max = 8` (`Si3N4`, `2.0 K`) | Mitigation |
| --- | --- | --- | --- | --- |
| **Thermo-optic phase drift** | $\Delta\phi_{\text{th}} = \frac{2\pi L_{\text{eff}}}{\lambda} \frac{dn}{dT} \Delta T$ | `L_eff = 200 um`, `1550 nm`, `dn/dT = 2.45e-5 K^-1` (`Si3N4` textbook) | `0.0397 rad` open-loop (`-3.97%` gain, `0.318 LSB`); `0.025 LSB` after pilot | WDM pilot tracking (`92%` assumed suppression) + `CH-06` athermal cladding |
| **Detector shot and thermal noise** | Gaussian at `10^(-SNR_dB / 20)` | `40.0 dB` electrical current SNR (`20.0 dB` optical SNR, assumption) | `sigma = 0.080 LSB` (`6.25 sigma` to `0.5 LSB` boundary) | Differential balanced PDs, TIA bandwidth matching, tile size limit |
| **Static fabrication perturbation** | Multiplicative Gaussian gain offset | `fab_sigma = 0.004` (assumption) | `0.032 LSB` open-loop; `0.017 LSB` with `50%` pilot factor | Factory LUT trim + periodic pilot calibration |
| **WDM adjacent-channel crosstalk** | Optical power ratio `10^(XT_dB / 10)` | `-26.0 dB` optical (`0.25%` power, assumption) | `sigma = 0.020 LSB` | Wider channel spacing, cascaded microring filters |
| **Per-slice ADC quantization** | Uniform rounding over `[0, M_max]` | `6`-bit slice ADC (assumption, avoids 16-bit high-speed ADC) | Max step `0.127 LSB` (`0.063 LSB` half-step) | Oversampled thresholded rounding to integer `0..8` |

> **Noise-cliff note:** Running the simulator at `30 dB` electrical SNR instead of `40 dB` pushes single-slice noise to `0.253 LSB` at `K = 8`, triggering frequent MSB-slice bit flips. Reducing tile length `K` or maintaining `>= 40 dB` electrical SNR (`20 dB` optical SNR) is a hard design constraint for exact bit-sliced FP16-equivalent recovery.

## Bit-sliced recombination and spatial-wavelength control

Each signed `12`-bit operand (covering FP16's `11`-bit significand plus sign under a shared block exponent) decomposes into unsigned base-$2^b$ slices $a_{k} = s_{a,k} \sum_{r=0}^{S-1} a_{k,r} 2^{br}$. Each tile routes positive and negative sign products onto differential optical rails so every detected intensity stays non-negative inside `[0, M_max]`:

$$P_{r,t}^{+} = \sum_{k:\,s_{a,k} s_{b,k} > 0} a_{k,r} b_{k,t}, \qquad P_{r,t}^{-} = \sum_{k:\,s_{a,k} s_{b,k} < 0} a_{k,r} b_{k,t}$$

After pilot-normalized readout and integer rounding ($\hat{P}_{r,t}^{\pm} = \operatorname{round}(Q_{\text{ADC}}(\tilde{P}_{r,t}^{\pm}))$), digital logic reconstructs the exact dot product by shift-and-add:

$$\hat{y} = \sum_{r=0}^{S-1} \sum_{t=0}^{S-1} 2^{b(r+t)} \left(\hat{P}_{r,t}^{+} - \hat{P}_{r,t}^{-}\right)$$

For spatial-wavelength error detection matching `photon_core_wdm_4ch`, a dedicated parity wavelength measures $P_{\text{parity}} = \sum_{c=0}^{C-1} P_c$. Any cycle where $|\hat{P}_{\text{parity}} - \sum_c \hat{P}_c| > \tau$ (`tau = 0.85 LSB`, simulation assumption) increments the fault counter driving the failover FSM.

## N+1 fault-isolation and live-calibration protocol

```mermaid
stateDiagram-v2
  [*] --> HEALTHY
  HEALTHY --> DRIFT_TRIM: residual > tau (1 cycle)
  DRIFT_TRIM --> HEALTHY: residual <= tau
  DRIFT_TRIM --> DEGRADED_RECAL: residual > tau (2 cycles)
  DEGRADED_RECAL --> HEALTHY: recalibration clears fault
  DEGRADED_RECAL --> ISOLATED_FAILOVER: residual > tau (>= 3 cycles)
  ISOLATED_FAILOVER --> [*]
```

All entries below are **Clock 2/3 design goals**, not shipping hardware specs.

| Form Factor | Core Count (Goal) | Spare Topology (Goal) | Calibration Trigger (Goal) | Failover Action (Goal) |
| --- | --- | --- | --- | --- |
| **Personal Computer** | 1 to 2 cores | Lane-level sparing inside blade | Idle-window pilot check + `DRIFT_TRIM` on parity miss | Disable faulty WDM lane; re-route onto healthy lanes |
| **Workstation** | 8 to 16 cores | `N + 1` spare Photon Core blade | Continuous pilot tracking + background recal sweep | Drain workload to spare blade; flag bay LED |
| **Stack** | 4 to 64 cores | `N + 1` per interlocking block | Tier-level blind-mate parity check (`CH-04`) | Bypass degraded tier vertically; hot-swap tier |
| **Rack** | 128+ cores | `N + 1` sled + redundant comb (`CH-03`) | Continuous telemetry + autonomous drift LUT | Live sled quarantine; zero-downtime optical route shift |

## Deterministic simulation results (`seed = 20261227`)

Generated verbatim by `python3 03_hardware/reliability/bit_sliced_error_sim.py --sweep` (`256` random trials per row, `bit_width = 12`, `slice_bits = 1`, `tile_len = 8`, `snr_db = 40.0`, `crosstalk_db = -26.0`, `fab_sigma = 0.004`, `slice_adc_bits = 6`, `direct_adc_bits = 8`, `pilot_suppression = 0.92`, all simulation assumptions).

> **Direct-analog baseline note:** Random uniform zero-mean dot products carry a crest-factor penalty below peak full-scale `[-FS, +FS]`, which combined with an `8`-bit direct ADC and drift places `direct_analog` at `3.36` ENOB even at `0.0 K`.

| Material | Delta T (K) | Open-Loop Drift (%) | Direct ENOB | Open-Loop ENOB | Pilot Bit-Sliced ENOB | Pilot Rel RMSE | Exact Match (%) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `Si` | 0.0 | +0.00% | 3.36 | 12.00 | 12.00 | 0.000000 | 100.0% |
| `Si` | 0.5 | -7.53% | 2.82 | 6.49 | 12.00 | 0.000000 | 100.0% |
| `Si` | 1.0 | -15.02% | 2.20 | 3.01 | 12.00 | 0.000000 | 100.0% |
| `Si` | 2.0 | -29.70% | 1.37 | 1.12 | 12.00 | 0.000000 | 100.0% |
| `Si` | 5.0 | -68.45% | 0.23 | 0.40 | 8.73 | 0.001927 | 99.6% |
| `Si` | 10.0 | -99.80% | 0.00 | 0.00 | 4.61 | 0.033417 | 39.8% |
| `Si3N4` | 0.0 | +0.00% | 3.36 | 12.00 | 12.00 | 0.000000 | 100.0% |
| `Si3N4` | 0.5 | -0.99% | 3.32 | 12.00 | 12.00 | 0.000000 | 100.0% |
| `Si3N4` | 1.0 | -1.99% | 3.29 | 12.00 | 12.00 | 0.000000 | 100.0% |
| `Si3N4` | 2.0 | -3.97% | 3.16 | 12.00 | 12.00 | 0.000000 | 100.0% |
| `Si3N4` | 5.0 | -9.91% | 2.61 | 5.87 | 12.00 | 0.000000 | 100.0% |
| `Si3N4` | 10.0 | -19.73% | 1.89 | 2.17 | 12.00 | 0.000000 | 100.0% |
| `athermal_goal` | 0.0 | +0.00% | 3.36 | 12.00 | 12.00 | 0.000000 | 100.0% |
| `athermal_goal` | 0.5 | -0.08% | 3.36 | 12.00 | 12.00 | 0.000000 | 100.0% |
| `athermal_goal` | 1.0 | -0.16% | 3.36 | 12.00 | 12.00 | 0.000000 | 100.0% |
| `athermal_goal` | 2.0 | -0.32% | 3.36 | 12.00 | 12.00 | 0.000000 | 100.0% |
| `athermal_goal` | 5.0 | -0.81% | 3.33 | 12.00 | 12.00 | 0.000000 | 100.0% |
| `athermal_goal` | 10.0 | -1.62% | 3.31 | 12.00 | 12.00 | 0.000000 | 100.0% |

**Parity failover FSM result (`4` WDM lanes, threshold `0.85 LSB`, rounded integer comparison, simulation):** `100.0%` detection (`8/8` injected fault cycles), max residual `4.0 LSB`. Transitions: cycle `10` `HEALTHY` -> `DRIFT_TRIM` (`1.0 LSB`), cycle `11` `DRIFT_TRIM` -> `DEGRADED_RECAL` (`1.0 LSB`), cycle `12` `DEGRADED_RECAL` -> `ISOLATED_FAILOVER` (`4.0 LSB`).

## Reproduce or extend

- Local check: `python3 03_hardware/reliability/bit_sliced_error_sim.py --self-test`
- Cloud artifact sweep: `gh workflow run cloud-test.yml --ref main -f script=sim-reliability`

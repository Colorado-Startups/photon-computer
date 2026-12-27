# Photon Computer

**An open-source community project from Photon Mountain designing the next generation of light-based computing across Personal Computer, Workstation, Stack, and Rack form factors.**

Photon Computer invites physicists, photonic IC designers, mechanical engineers, 3D artists, compiler builders, and curious peers to design a computer powered by light: massive data throughput, extreme speed, extreme reliability, and a fraction of today's energy and cooling water.

```mermaid
flowchart TB
  CORE["Modular Photon Core (Shared Open Spec)<br/>Comb Laser + Optical Clock | TFLN/SiN Compute Die | Optical Memory | Blind-Mate Optical Bus"]
  CORE --> PC["Personal Computer<br/>Silent desk cube<br/>1 to 2 cores · sub-15 W goal"]
  CORE --> WS["Workstation<br/>Modular crystal blades<br/>8 to 16 cores · local AI & sim"]
  CORE --> ST["Stack<br/>Interlocking optical tower<br/>Vertical blind-mate light buses"]
  CORE --> RK["Rack<br/>Zero-water dry cooling<br/>128+ cores · all-optical fabric"]
```

## Live surfaces

| Surface | Link | What lives there |
| --- | --- | --- |
| **Interactive 3D Explorer** | [colorado-startups.github.io/photon-computer](https://colorado-startups.github.io/photon-computer/) | Orbit, explode, and switch between Personal Computer, Workstation, Stack, and Rack in your browser |
| **Project Board** | [Project #65 ("Photon Computer")](https://github.com/orgs/Colorado-Startups/projects/65) | Session-sized mini-plans for features and improvements (`Ideas`, `Next`, `Doing`, `Done`) |
| **GitHub Discussions** | [Discussions](https://github.com/Colorado-Startups/photon-computer/discussions) | Architecture debates, global research watch, Q&A, and 3D/CAD showcase |
| **GitHub Issues** | [Issues](https://github.com/Colorado-Startups/photon-computer/issues) | Bounded bugs, fact corrections, and quick fixes |
| **Wiki** | [Wiki](https://github.com/Colorado-Startups/photon-computer/wiki) | Visual onboarding, research atlas, and architecture guide |
| **Corridor Anchor** | [photonmountain.co](https://photonmountain.co) | Colorado's Front Range computing-with-light corridor |

## Three clocks (honesty first)

We keep what operates today strictly separate from what is piloting now and what lives on the 5 to 20 year horizon.

| Clock | Status | Examples |
| --- | --- | --- |
| **Clock 1: Operating today (2026)** | Shipping or open to run now | Optical fiber interconnects, NIST Boulder ISO-5 Microfabrication Facility, open photonic PDKs (`gdsfactory`, `SiEPIC`, `Meep`), `build123d`, Blender, Three.js |
| **Clock 2: Piloting or standing up (2026 to 2028)** | Early hardware, pilots, or planned fabs | Co-packaged optics entering production (Nvidia, 2026), Q.ANT TFLN NPU 2 pilot at LRZ (March 2026), QPICs turnkey PIC fab planned at Quantum Commons in Arvada |
| **Clock 3: Horizon vision (2031 to 2046)** | Open physics and engineering challenges | Native non-volatile optical RAM, picowatt optical nonlinear gates, room-temperature chip-scale comb engines, blind-mate optical Stacks, sub-15 W Personal Photon Computers |

## How to join in

| Your craft | Start here |
| --- | --- |
| **Physicists and optical researchers** | `01_vision/research_atlas.md` and `02_challenges/` |
| **Photonic IC designers** | `03_hardware/photonic_ic/` (`gdsfactory` WDM MZI + microring starter) |
| **Mechanical CAD engineers** | `03_hardware/mechanical_cad/` (`build123d` Photon Core + 4 enclosures) |
| **3D artists and WebGL builders** | `05_3d_vision/` and `viewer/` (Blender, Three.js, open-weight 3D) |
| **Reliability and compiler engineers** | `02_challenges/CH-05_reliability_and_precision.md` and `CH-07_photonic_compiler_isa.md` |
| **Sci-fi and systems thinkers** | `01_vision/scifi_inspirations.md` and Discussions |

Read [CONTRIBUTING.md](CONTRIBUTING.md) before your first pull request.

## Licensing

Everything owned by Colorado Startups in this repository is dedicated to the public domain under **CC0 1.0** (`LICENSE`), and code is dual-licensed **CC0 1.0 OR 0BSD**. Third-party exceptions (vendored `voice_lint.py` under Apache-2.0, `CODE_OF_CONDUCT.md` under CC BY-SA 4.0, and vendored Three.js under MIT once added) are listed in [LICENSING.md](LICENSING.md).

---

a Colorado Startups project
A joint effort with Colorado Compute

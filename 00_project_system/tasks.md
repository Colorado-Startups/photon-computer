# Tasks

*Canonical work ledger for Photonic Computer. Features and improvements live as mini-plan cards on [Project Board #65 ("Photonic Computer")](https://github.com/orgs/Colorado-Startups/projects/65) (`Ideas`, `Next`, `Doing`, `Done`). Bounded bugs, errors, and quick fixes live in [GitHub Issues](https://github.com/Colorado-Startups/photonic-computer/issues) (off-board). Lifecycle: [`task_protocol.md`](task_protocol.md).*

```mermaid
flowchart LR
  BOARD["Project Board #65<br/>12 mini-plan cards"] --> PR["Branch + Signed Commit<br/>CI + Pinned-SHA Review"]
  ISSUES["GitHub Issues (Off-Board)<br/>#11, #12, #17 open · #9-#10 closed"] --> PR
  PR --> DONE["Merged to main<br/>Pages + Wiki mirror"]
```

## Active queue ([Project Board #65](https://github.com/orgs/Colorado-Startups/projects/65))

- **2 Done (`P0`/`P1`):** Foundation Launch; Extreme Reliability Spec (`CH-05`)
- **3 Next (`P1`):** Photon Core v0.2 PIC Cell, Three-Tier CAD Pack, Blind-Mate Expanded-Beam Standard (`CH-04`)
- **2 Next (`P2`):** Open Photonic Memory Testbed (`CH-01`), Chip-Scale Comb & Sub-15 W Personal Budget (`CH-03` & `CH-09`)
- **5 Ideas (`P2`/`P3`):** Picowatt Nonlinearity FDTD (`CH-02`), Zero-Water Athermal Packaging (`CH-06`), Photonic Compiler IR (`CH-07`), Hero 3D Concept Pack (open tools; Meshy deferred), Reusable 6-Region Template

## Open bounded issues (off-board)

| Issue | Scope | Labels |
| --- | --- | --- |
| [#11](https://github.com/Colorado-Startups/photonic-computer/issues/11) | Re-verify 2027 status of QPICs Arvada fab & NIST/JILA microcombs | `fact-correction`, `good first issue`, `P2` |
| [#12](https://github.com/Colorado-Startups/photonic-computer/issues/12) | Automated WCAG 2.2 AA & zero-console-error check in `pages.yml` | `viewer`, `accessibility`, `tooling`, `P2` |
| [#17](https://github.com/Colorado-Startups/photonic-computer/issues/17) | Add inline SVG favicon in `viewer/index.html` to eliminate `/favicon.ico` 404 | `viewer`, `tooling`, `good first issue`, `P2` |

## Seeded GitHub Discussions

- [#5 Announcements](https://github.com/Colorado-Startups/photonic-computer/discussions/5): Welcome to Photonic Computer
- [#6 Ideas](https://github.com/Colorado-Startups/photonic-computer/discussions/6): Architecture & 3 Form Factors
- [#7 Q&A](https://github.com/Colorado-Startups/photonic-computer/discussions/7): Global Research Watch
- [#8 Show and tell](https://github.com/Colorado-Startups/photonic-computer/discussions/8): 3D Vision, CAD, Photonic Chips & Sci-Fi Concepts

## Done ledger

| Date | Milestone | Outcome |
| --- | --- | --- |
| `2026-12-27` | Repository, CI & Ruleset (`PR #1`) | Public `Colorado-Startups/photonic-computer` initialized; Bastion CI + ruleset `#30636279` (`ci / ci-ok`, `voice-check`, `secret scan`, `DCO`) active |
| `2026-12-27` | Vision & 10 Challenges (`PR #2`) | Shipped `01_vision/` (4 form factors, Three Clocks, global research atlas, sci-fi archive) and `02_challenges/CH-01..CH-10` |
| `2026-12-27` | Hardware & 3D Starters (`PR #3`) | Shipped `gdsfactory`, `build123d`, `pymeep`, Blender starters, `provenance.json`, and `cloud-test.json` wiring |
| `2026-12-27` | 3D Explorer & Wiki (`PR #4`) | Shipped vendored MIT Three.js `0.170.0` explorer in `viewer/` and 7 visual pages in `wiki/` |
| `2026-12-27` | Board #65, Discussions & Issues | Published public Project Board #65 (12 cards), Discussions `#5`-`#8`, and bounded Issues `#9`-`#12` |
| `2026-12-27` | Wiki Mirror & Cloud PIC/CAD Pins (`PR #14`, Issues `#9`-`#10`) | Bootstrapped GitHub Wiki and ran `wiki.yml` (`52135070336`); pinned `gdsfactory==9.45.0` (`52135710405`, GDS+GLB, 0 overlaps) and `build123d==0.14.0` (`52135714155`, 10 STEP/STL files) |
| `2026-12-27` | CH-05 Reliability Spec v0.1 | Shipped `03_hardware/reliability/CH05_reliability_spec.md`, deterministic stdlib simulator (`bit_sliced_error_sim.py`), CI wiring, and `sim-reliability` cloud sweep |
| `2026-12-27` | Three-Tier Form-Factor Refactor (`PR #16`) | Standardized on 3 tiers (`Personal`, `Stack`, `Rack`), merging Workstation into a 1-tier `Stack` across docs, CAD, Blender, Three.js viewer, and Wiki |
| `2026-12-27` | Photonic Computer Rename | Updated 31 repo files, repo metadata, Project Board #65 README/cards, Discussions `#5`-`#6`, and filed Issue `#17` for `Colorado-Startups/photonic-computer` |

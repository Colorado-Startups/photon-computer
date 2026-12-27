# Tasks

*Canonical work ledger for Photon Computer. Features and improvements live as mini-plan cards on the public Org Project Board (`Ideas`, `Next`, `Doing`, `Done`). Bounded bugs, errors, and quick fixes live in GitHub Issues (off-board). Lifecycle: [`task_protocol.md`](task_protocol.md).*

```mermaid
flowchart LR
  BOARD["Org Project Board<br/>Feature & improvement mini-plans"] --> PR["Branch + Signed Commit<br/>CI + Pinned-SHA Review"]
  ISSUES["GitHub Issues (Off-Board)<br/>Bugs · Fact checks · Quick fixes"] --> PR
  PR --> DONE["Merged to main<br/>Pages + Wiki auto-publish"]
```

## Active waves

| Wave | Scope | Status |
| --- | --- | --- |
| **PR #1** | Foundation, CC0 1.0 licensing, Bastion CI, hooks, integrity gate, minimal Pages entry | In progress |
| **PR #2** | Vision architecture (4 form factors), Three Clocks, global research atlas, sci-fi archive, 10 challenges | Queued |
| **PR #3** | Starter `gdsfactory`, `build123d`, `pymeep`, and Blender scripts + `cloud-test.json` wiring | Queued |
| **PR #4** | Vendored Three.js interactive 3D explorer + visual `wiki/` mirror | Queued |
| **Post-launch** | Org Project Board (12 mini-plan cards), 4 Discussions, bounded starter Issues, Photon Mountain cross-link | Queued |

## Done ledger

| Date | Milestone | Outcome |
| --- | --- | --- |
| `2026-12-27` | Repository created | Public `Colorado-Startups/photon-computer` initialized with topics, labels, Discussions, Wiki, Projects, Pages (`workflow`), and squash-only merge settings |

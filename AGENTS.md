# Photonic Computer: Agent Instructions

Canonical guide for AI coding agents and automated contributors working in `Colorado-Startups/photonic-computer`. [`CLAUDE.md`](CLAUDE.md) points here.

## Precedence

| Rule | Winner |
| --- | --- |
| House rules | Writing, gates, delegation, keys, and compute spend |
| Repo truth | `01_vision/three_clock_roadmap.md` and `LICENSING.md` win over older notes |
| Voice | Zero em dashes and zero spaced en dashes everywhere |

## Core rules (non-negotiable)

1. **No em dashes, ever.** Replace with commas, semicolons, periods, or parentheses. Spaced en dashes are blocked too.
2. **Never invent a figure, institution, status, or quote.** Cite a verified source or label the number a goal or horizon target.
3. **Keep the three clocks apart.** Clock 1 (operating today, 2026), Clock 2 (piloting or standing up, 2026 to 2028), and Clock 3 (5 to 20 year horizon) never blur.
4. **Corridor accuracy guardrails.**
   - Name `QPIC, Inc. (QPICs)` at the Colorado School of Mines-owned, Elevate Quantum-developed Quantum Commons in Arvada; state standing up / planned, not yet announced operating at scale as of `2026-12-27`.
   - Write `NLR (formerly NREL)` on first reference.
   - Cite NOAA Chemical Sciences Lab + NIST Boulder strictly for verified dual-comb open-path atmospheric laser spectroscopy research, not as a verified photonics compute anchor.
5. **Navy ink floor.** `#001970` is the darkest ink anywhere in `viewer/` and rendered docs. Never use `#000`, `#000000`, `#000f`, `rgb(0,0,0)`, `black`, or `#131A33`. On light grounds (`#FFFFFF`, `#F6F7FB`), use `Alpenglow Deep #C43C1C`, `Violet Deep #5636D6`, and `Gold Deep #8A6212` for accent text.
6. **Required footer lines.** Every public landing surface (`README.md`, `viewer/index.html`, `wiki/Home.md`) ends with `"a Colorado Startups project"` followed by `"A joint effort with Colorado Compute"`. Never call them a coalition or merge their marks.
7. **Cloud-first compute and $0 spend.** Keep heavy `gdsfactory`, `build123d`, `pymeep`, and Blender Cycles jobs off local laptops; wire them into `.github/cloud-test.json`. Spend `$0` across all lanes.

## Work tracking split

| Item | Where it lives | Content rule |
| --- | --- | --- |
| **Features & improvements** | Org Project Board (`Ideas`, `Next`, `Doing`, `Done`) | Session-sized mini-plans: outcome, scope and non-goals, dependencies, acceptance checks |
| **Bugs, errors, quick fixes** | GitHub Issues (off-board) | Bounded reproduction or evidence, expected vs actual, acceptance |
| **Open vision & research debate** | GitHub Discussions | Announcements, Ideas, Q&A, Show and tell |

## Git and pull requests

- Work on a dedicated branch off `origin/main` and sign off every commit (`git commit -s`, DCO).
- Enable local hooks once per clone: `git config core.hooksPath .githooks`.
- Never push directly to `main`, force-push, use `--no-verify`, or commit secrets.
- Every pull request passes `ci / ci-ok`, `voice-check`, `secret scan`, and (when active) `DCO`, plus 1 fresh independent AI review at pinned head SHA before squash merge (`--match-head-commit <sha>`).

## Commands

| Task | Command |
| --- | --- |
| Voice lint self-test | `python3 04_tools/voice_lint.py --self-test` |
| Integrity & navy-floor check | `python3 04_tools/check_repo_integrity.py --self-test && python3 04_tools/check_repo_integrity.py` |
| Voice hook self-test | `bash .claude/hooks/pm-check-voice.sh --self-test` |
| Bypass guard self-test | `bash .claude/hooks/pm-guard-bypass.sh --self-test` |
| Pre-commit self-test | `bash .githooks/pre-commit --self-test` |
| Cloud jobs | `gh workflow run cloud-test.yml --ref <branch> -f script=<name>` |

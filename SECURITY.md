# Security

## Scope

This repository holds open-source documentation, vision architecture, physics challenges, parametric hardware code (`gdsfactory`, `build123d`, `pymeep`), 3D scripts, and a static browser 3D explorer deployed to GitHub Pages. There is no database, login flow, user tracking, or stored secret.

```mermaid
flowchart LR
  DEV["Commit + Local Hooks<br/>.githooks/ & .claude/hooks/"] --> CI["Required PR Checks<br/>ci-ok · voice-check · secret scan · DCO"]
  CI --> PAGES["GitHub Pages<br/>Static Three.js 3D Explorer"]
```

## Reporting a vulnerability

Use [GitHub private vulnerability reporting](https://github.com/Colorado-Startups/photonic-computer/security/advisories/new) first so only maintainers see the report, or email **paul@coloradostartups.org**. Never open a public issue for a suspected secret leak.

If you spot a committed secret, report its path without pasting its value. We treat exposed credentials as compromised and rotate them immediately. First reply goal: within seven days (no bug bounty).

## Controls in place

| Control | Scope | Implementation |
| --- | --- | --- |
| **Secret scanning** | Git history and PR diffs | GitHub push protection plus `gitleaks` binary (`8.30.1`, SHA-256 verified) in `.github/workflows/secret-scan.yml` |
| **Branch protection** | Required checks on `main` | No direct push or force-push; squash-only merge after required CI checks pass |
| **Supply chain** | Action pinning and updates | Full commit SHA pins on every workflow `uses:`; weekly Dependabot updates |
| **Least privilege** | Workflow permissions | Top-level `contents: read`; write scope restricted to deploy/publish jobs only |
| **Zero external CDN runtime** | Browser 3D viewer | Vendored dependencies and static GitHub Pages delivery |
| **Local hooks** | Stdlib gates | `.githooks/pre-commit`, `.claude/hooks/`, and `04_tools/` |

## Known gaps

- **Single human maintainer:** GitHub does not let a PR author approve their own pull request, so CI checks plus independent AI review at pinned head SHA serve as the merge gate.
- **Client hooks are advisory for humans:** Local `--no-verify` skips client hooks only; server rulesets enforce checks on pull requests.

## Licensing

Owned content and hardware designs are dedicated under `CC0 1.0` (`CC0 1.0 OR 0BSD` for code). See [LICENSING.md](LICENSING.md).

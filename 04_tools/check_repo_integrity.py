#!/usr/bin/env python3
"""Standard-library repository integrity and navy-ink-floor check.

Checks:
1. Required foundation files exist.
2. When 02_challenges/ exists, CH-01..CH-10 specs carry required headings.
3. When 05_3d_vision/provenance.json exists, every asset entry carries required fields.
4. Scans viewer/ (.html, .css, .js, excluding viewer/vendor/) and fails on pure black ink,
   enforcing the Colorado Startups Brand navy floor (#001970).

Usage:
  python3 04_tools/check_repo_integrity.py
  python3 04_tools/check_repo_integrity.py --self-test
"""

from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path

REQUIRED_ROOT_FILES = (
    "LICENSE",
    "LICENSING.md",
    "README.md",
    "AGENTS.md",
    "CLAUDE.md",
    "CONTRIBUTING.md",
    "00_project_system/tasks.md",
)

REQUIRED_CHALLENGE_HEADINGS = (
    "## Problem Statement",
    "## Current State",
    "## Target Goal",
    "## How to Contribute",
)

REQUIRED_PROVENANCE_KEYS = (
    "asset",
    "tool",
    "license",
    "ai_generated",
    "source_notes",
)

# Catch pure black literals across hex, rgb/rgba, hsl/hsla, and CSS keyword forms.
PURE_BLACK_PATTERNS = (
    ("hex-black-3", re.compile(r"#000(?![0-9a-fA-F])")),
    ("hex-black-4", re.compile(r"#000[fF](?![0-9a-fA-F])")),
    ("hex-black-6", re.compile(r"#000000(?![0-9a-fA-F])")),
    ("hex-black-8", re.compile(r"#000000[fF]{2}(?![0-9a-fA-F])")),
    ("rgb-black", re.compile(r"rgba?\(\s*0\s*,\s*0\s*,\s*0\s*(?:,|\))", re.IGNORECASE)),
    ("hsl-black", re.compile(r"hsla?\(\s*0\s*,\s*0%\s*,\s*0%\s*(?:,|\))", re.IGNORECASE)),
    ("css-black-keyword", re.compile(r"(?:color|background|background-color|border-color|fill|stroke)\s*:\s*black\b", re.IGNORECASE)),
    ("summit-night-forbidden", re.compile(r"#131[aA]33(?![0-9a-fA-F])")),
)


def scan_pure_black(text: str, rel_path: str) -> list[str]:
    findings: list[str] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        for name, rx in PURE_BLACK_PATTERNS:
            if rx.search(line):
                findings.append(f"{rel_path}:{lineno}: FAIL [{name}] forbidden dark ink (floor is #001970)")
    return findings


def check_repo(root: Path) -> list[str]:
    errors: list[str] = []

    for rel in REQUIRED_ROOT_FILES:
        if not (root / rel).is_file():
            errors.append(f"{rel}: FAIL [missing-file] required file is missing")

    ch_dir = root / "02_challenges"
    if ch_dir.is_dir():
        for idx in range(1, 11):
            prefix = f"CH-{idx:02d}_"
            matches = sorted(ch_dir.glob(f"{prefix}*.md"))
            if len(matches) != 1:
                errors.append(f"02_challenges/: FAIL [challenge-parity] expected 1 file for {prefix}*.md, found {len(matches)}")
                continue
            body = matches[0].read_text(encoding="utf-8")
            rel = str(matches[0].relative_to(root))
            for heading in REQUIRED_CHALLENGE_HEADINGS:
                if heading not in body:
                    errors.append(f"{rel}: FAIL [challenge-heading] missing '{heading}'")

    prov = root / "05_3d_vision" / "provenance.json"
    if prov.is_file():
        try:
            data = json.loads(prov.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"05_3d_vision/provenance.json: FAIL [invalid-json] {exc}")
            data = None
        if isinstance(data, dict) and isinstance(data.get("assets"), list):
            for i, entry in enumerate(data["assets"]):
                if not isinstance(entry, dict):
                    errors.append(f"05_3d_vision/provenance.json: FAIL [entry-{i}] must be an object")
                    continue
                for key in REQUIRED_PROVENANCE_KEYS:
                    if key not in entry:
                        errors.append(f"05_3d_vision/provenance.json: FAIL [entry-{i}] missing key '{key}'")
        elif data is not None:
            errors.append("05_3d_vision/provenance.json: FAIL [schema] expected top-level object with 'assets' list")

    viewer_dir = root / "viewer"
    if viewer_dir.is_dir():
        for path in sorted(viewer_dir.rglob("*")):
            if not path.is_file():
                continue
            rel_parts = path.relative_to(viewer_dir).parts
            if rel_parts and rel_parts[0] == "vendor":
                continue
            if path.suffix.lower() not in {".html", ".css", ".js"}:
                continue
            text = path.read_text(encoding="utf-8")
            errors.extend(scan_pure_black(text, str(path.relative_to(root))))

    return errors


def self_test() -> int:
    failures: list[str] = []

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for rel in REQUIRED_ROOT_FILES:
            p = root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("ok\n", encoding="utf-8")

        # Clean baseline passes
        if errs := check_repo(root):
            failures.append(f"clean baseline failed: {errs}")

        # Pure black forms must fail
        for sample in (
            "a { color: #000; }",
            "a { color: #000000; }",
            "a { color: #000f; }",
            "a { background: rgb(0, 0, 0); }",
            "a { background: hsl(0,0%,0%); }",
            "a { color: black; }",
            "a { color: #131A33; }",
        ):
            if not scan_pure_black(sample, "viewer/test.css"):
                failures.append(f"did not catch forbidden ink: {sample}")

        # Brand navy floor must pass
        if scan_pure_black("a { color: #001970; background: #F6F7FB; }", "viewer/test.css"):
            failures.append("false positive on #001970 / #F6F7FB")

        # Missing challenge heading must fail
        ch = root / "02_challenges"
        ch.mkdir()
        for i in range(1, 11):
            body = "\n".join(REQUIRED_CHALLENGE_HEADINGS) + "\n"
            if i == 1:
                body = "## Problem Statement\n"
            (ch / f"CH-{i:02d}_topic.md").write_text(body, encoding="utf-8")
        errs = check_repo(root)
        if not any("challenge-heading" in e for e in errs):
            failures.append(f"did not catch missing challenge heading: {errs}")

        # Invalid provenance entry must fail
        prov_dir = root / "05_3d_vision"
        prov_dir.mkdir()
        (prov_dir / "provenance.json").write_text(json.dumps({"assets": [{"asset": "a.glb"}]}), encoding="utf-8")
        errs = check_repo(root)
        if not any("missing key" in e for e in errs):
            failures.append(f"did not catch missing provenance key: {errs}")

    if failures:
        for f in failures:
            print(f"self-test: FAIL: {f}")
        return 1
    print("self-test: PASS (integrity, ink floor, challenge headers, provenance)")
    return 0


def main() -> int:
    if len(sys.argv) == 2 and sys.argv[1] == "--self-test":
        return self_test()
    root = Path(__file__).resolve().parent.parent
    errors = check_repo(root)
    if errors:
        for e in errors:
            print(e)
        return 1
    print("check_repo_integrity: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

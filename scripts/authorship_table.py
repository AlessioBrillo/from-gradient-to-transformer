"""Print the evidence git has about who wrote each exercise and proof. Read-only.

Git cannot say who wrote a file: every commit is under the repository owner's account. What it
can show is when a file first appeared and whether any commit that touched it carries a
`Co-Authored-By` trailer. This script prints those facts next to the current `authorship`
label, so the owner can confirm or correct each row. It never writes a label: the labels are
the owner's statement, and a guess here would defeat their purpose.

    python scripts/authorship_table.py > authorship-review.md
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KINDS = ("exercises", "proofs")


def _git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=False
    ).stdout


def _label(path: Path) -> str:
    for line in path.read_text(encoding="utf-8").splitlines()[1:12]:
        if line.startswith("authorship:"):
            return line.split(":", 1)[1].strip() or "(empty)"
        if line.strip() == "---":
            break
    return "-"


def rows() -> list[tuple[str, str, str, int, int]]:
    out = []
    for phase in sorted(ROOT.glob("vault/0[1-7]_*")):
        for kind in KINDS:
            for f in sorted((phase / kind).glob("*.md")):
                rel = f.relative_to(ROOT).as_posix()
                dates = _git("log", "--follow", "--format=%ad", "--date=short", "--", rel).split()
                body = _git("log", "--follow", "--format=%B%x00", "--", rel)
                commits = [b for b in body.split("\x00") if b.strip()]
                co = sum("co-authored-by:" in b.lower() for b in commits)
                out.append((rel, _label(f), dates[-1] if dates else "?", len(commits), co))
    return out


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("| File | Label now | First commit | Commits | Co-Authored-By | Your label |")
    print("|---|---|---|---|---|---|")
    for rel, label, first, n, co in rows():
        print(f"| {rel} | {label} | {first} | {n} | {co} | |")
    return 0


if __name__ == "__main__":
    sys.exit(main())

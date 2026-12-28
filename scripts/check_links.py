#!/usr/bin/env python3
"""Check that every vault wikilink resolves to a real file.

`check_vault.py` checks link *degree*, tags and MOC coverage — it does not check
that a link's target exists. Moving five notes out of `06_production_ai/notes/`
on 2026-10-11 rewrote ~130 references, and a missed one would leave a dead link
that nothing else catches. This script is that safety net.

Scope: the **live** vault (`vault/01_*` to `vault/07_*`), `portfolio/`, `docs/` and the root
documents. `archive/` (the process documents ADR-0031 froze, moved there on
2026-11-16) and `vault/00_meta/` (whose progress log is a dated journal) are excluded
by default and reported separately, because they carry real pre-existing dead
links (`[[04_nlp_and_transformers/notes/attribution-patching]] points at a note
that was never written, `[[03-progress-log]]` uses hyphens where the file uses
underscores, and `04_conventions.md` uses `[[links]]` and `[[wikilink]]` as
literal examples). Fixing those is a separate, dated piece of work; silently
ignoring them is not, so the count is printed either way.

`results/remote/` is skipped outright: it is gitignored staging that holds
whole downloaded copies of this repository, and until 2026-11-16 a link could
resolve against a file that exists only in one of those untracked copies - a
locally-green check that a clean clone would not reproduce.

Run: `make check-links` (also a CI step), or `--archive` to fold the archive
into the failure set.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

LIVE_TOP = ("vault", "portfolio", "docs", "configs", "scripts", "src", "notebooks", "results")
LIVE_ROOT_DOCS = ("README.md", "CLAUDE.md", "CONTEXT.md")
ARCHIVE_DIRS = "vault/00_meta/"

SKIP_DIRS = {".venv", ".git", ".obsidian", "_site", "node_modules", "__pycache__", ".pytest_cache"}
# The alias separator may be written `\|` — the Markdown-table escape for a
# pipe, which is how wikilinks with aliases must appear inside tables
# (e.g. `[[note\|alias]]` in a `|`-delimited row). Without the optional
# backslash the target group swallows it, and then whether the link
# resolves depends on the OS: on Windows `Path("a\\")` drops the trailing
# separator, on Linux it is a filename character. Caught by CI on Linux
# with a locally-green run on Windows — the exact class of platform-
# dependent green this repo does not accept.
WIKILINK = re.compile(r"\[\[([^\]|#]+?)(?:#[^\]|]*)?(?:\\?\|[^\]]*)?\]\]")

CODE = re.compile(r"```.*?```|`[^`\n]*`", re.DOTALL)
#: A Markdown link to a path: no scheme, no pure anchor, and a dot or a slash (maths writes f(x)).
RELATIVE_LINK = re.compile(r"\]\((?![a-z]+:|#)([^)\s#]*[./][^)\s#]*)(?:#[^)\s]*)?\)")


def _collect(root: Path) -> tuple[list[Path], set[str]]:
    """Markdown files plus every resolvable link target name."""
    md_files: list[Path] = []
    known: set[str] = set()
    for folder, subfolders, names in root.walk():
        # Pruned before the walk enters them: .venv alone holds tens of thousands of files.
        subfolders[:] = [
            d for d in subfolders
            if d not in SKIP_DIRS and (folder / d).relative_to(root).parts != ("results", "remote")
        ]
        for name in names:
            path = folder / name
            rel = path.relative_to(root)
            known.add(rel.with_suffix("").as_posix())
            known.add(rel.as_posix())
            known.add(path.stem)
            if path.suffix == ".md":
                md_files.append(path)
    return md_files, known


def _resolve(target: str, known: set[str]) -> bool:
    # A bare name resolves anywhere, as in Obsidian. A path must be right: matching its last part
    # alone hid five wrong folders until 2026-12-24.
    return target in known


def dead_relative_links(md: Path) -> list[str]:
    """Targets of `[text](relative/path)` that do not exist. Code is skipped."""
    text = CODE.sub("", md.read_text(encoding="utf-8", errors="replace"))
    return [t for t in RELATIVE_LINK.findall(text) if not (md.parent / t).exists()]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--archive",
        action="store_true",
        help="Also fail on dead links inside the frozen vault/00_meta/.",
    )
    args = parser.parse_args(argv)

    md_files, known = _collect(REPO_ROOT)

    def in_scope(path: Path) -> bool:
        rel = path.relative_to(REPO_ROOT)
        if args.archive:
            return True
        if len(rel.parts) == 1:
            return rel.name in LIVE_ROOT_DOCS
        return rel.parts[0] in LIVE_TOP and rel.parts[:2] != ("vault", "00_meta")

    broken: list[str] = [
        f"{md.relative_to(REPO_ROOT).as_posix()}: ({target})"
        for md in sorted(md_files)
        for target in dead_relative_links(md)
    ]
    archive_broken: list[str] = []
    total = 0
    for md in sorted(md_files):
        text = md.read_text(encoding="utf-8", errors="replace")
        for m in WIKILINK.finditer(text):
            target = m.group(1).strip()
            if not target:
                continue
            total += 1
            if _resolve(target, known):
                continue
            entry = f"{md.relative_to(REPO_ROOT).as_posix()}: [[{target}]]"
            if in_scope(md):
                broken.append(entry)
            else:
                archive_broken.append(entry)

    if archive_broken:
        print(
            f"check-links: {len(archive_broken)} dead link(s) in the frozen "
            f"{ARCHIVE_DIRS} (reported, not enforced).\n"
        )

    if broken:
        print(f"check-links: {len(broken)} broken link(s); {total} wikilinks read\n")
        for b in broken:
            print(f"  - {b}")
        return 1

    print(f"check-links: {total} wikilink(s) and every relative link checked — all resolve.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

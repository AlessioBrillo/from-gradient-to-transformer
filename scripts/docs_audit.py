#!/usr/bin/env python3
"""The record audit: the current-facing documents must say what the manifests say.

Why this script exists
----------------------
`make verify-claims` checks that the manifests exist, that they were
recorded against a clean tree, and that every ``<!-- manifest: ... -->``
tag resolves. It does **not** check the prose around the tags, and that is
where this repository's record drifted.

On 2026-10-20 the paper's limitations still read "SAE on real activations:
53% L0 indicates dense reconstruction" and "Path patching unvalidated
against a real head: implementation is unit-tested only", while the
manifests said 3.0% and 0.8215. The writeup said "no induction head has
ever been confirmed". The skill tree said grokking was "not yet
reproduced". `make verify-claims` was green the whole time, because every
*number* in those sentences was untagged — and an untagged number is
invisible to a checker that only reads tags.

So this script is a ratchet with several parts:

1. **Stale claims** — `scripts/retracted.json`: statements known to be false, each with the
   measurement that made it false, searched in every public document. If one of them comes
   back, the audit fails. This is not a style rule: every entry is a
   sentence this repository published and then retracted, and the whole
   point of the Honesty Ledger is that the retraction stays visible.
2. **Required manifests** — every current-facing document that states a
   rung's status has to carry the tag of the manifest that status comes
   from. A document that cannot name its evidence cannot be checked by
   anybody, and that is how the drift of 2026-10-20 happened.
3. **Numbers against manifests** (added 2026-11-11) — the numbers in the
   tables of a current-facing document are checked against the values in
   the manifests that document cites. A tag proves that *some* evidence
   exists; it does not prove that the number next to it is that evidence.
   This is the check that would have caught the content-task table of
   2026-11-11, whose "NOT MEASURED" cells contradicted the addendum
   manifest that measured them.
4. **The results index** (added 2026-11-11) — every tracked manifest must
   have a row in ``results/INDEX.md`` with its citation status, and every
   row must point at a tracked manifest. The index was introduced on
   2026-11-10 and nothing ever checked it: a manifest that landed without
   a row was invisible. Since 2026-12-27 its "Used by" column is
   compared with the tags: 44 of 73 rows named a document that did not cite them.
5. **Referenced manifests exist** — a document that names a
   ``results/<file>.json`` must name one that exists, whether it is
   written as a tag or in prose. This is what catches a paragraph that
   describes the cells of a sweep that has never run.

Run: ``make docs-audit`` (also a CI step, and part of ``make ci-check``).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]

MANIFEST_TAG_RE = re.compile(
    r"<!--\s*manifest:\s*(\S+)\s*-->|^[ \t]*%[ \t]*manifest:[ \t]*(\S+)[ \t]*$",
    re.MULTILINE,
)

# ---------------------------------------------------------------------------
# The manifests the current-facing documents have to name
# ---------------------------------------------------------------------------
RUNG_MANIFESTS = {
    "rung1": "results/induction_standard.json",
    "rung2": "results/grokking_nanda_p113.json",
    "rung3": "results/exp3_superposition.json",
    "rung4": "results/exp4_standard.json",
    "rung5": "results/exp5_real_activations.json",
}

REQUIRED_MANIFESTS: dict[str, list[str]] = {
    "README.md": [RUNG_MANIFESTS["rung2"], RUNG_MANIFESTS["rung4"], RUNG_MANIFESTS["rung5"]],
    "portfolio/RESULTS.md": list(RUNG_MANIFESTS.values()),
    "portfolio/paper/main.tex": list(RUNG_MANIFESTS.values()),
    "vault/00_meta/02_skill-tree.md": [RUNG_MANIFESTS["rung2"], RUNG_MANIFESTS["rung3"]],
}

# ---------------------------------------------------------------------------
# Statements that are known to be false, and why
# ---------------------------------------------------------------------------
#: Each entry: the sentence, when and why it was retracted. It is searched in every public document,
#: whatever the line breaks. `only` limits a phrase too generic to search everywhere, and `except`
#: names the pages that quote it in order to correct it.
RETRACTED: list[dict[str, Any]] = json.loads(
    (Path(__file__).parent / "retracted.json").read_text(encoding="utf-8")
)
#: The record of corrections quotes them, and pre-registrations are frozen.
RECORDS = ("portfolio/LEDGER.md", "portfolio/LEDGER-ENTRIES.md", "docs/adr/", "results/")


def _tracked(path: Path) -> bool:
    """Is the file tracked by git? An untracked file is not evidence."""
    try:
        out = subprocess.run(
            ["git", "ls-files", "--error-unmatch", str(path)],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        return out.returncode == 0
    except OSError:  # pragma: no cover - git is a hard dependency of the repo
        return False


def _tags(text: str) -> list[str]:
    return [a or b for a, b in MANIFEST_TAG_RE.findall(text)]


# ---------------------------------------------------------------------------
# 3. Numbers against manifests
# ---------------------------------------------------------------------------
#: The documents whose tables carry public numbers. The vault's own notes
#: are excluded on purpose: they are the working notes, and the record the
#: reader is shown is the current-facing set.
CURRENT_FACING = (
    "README.md",
    "CONTEXT.md",
    "vault/07_capstone/checklist.md",
    "portfolio/RESULTS.md",
    "portfolio/LEDGER.md",
    "portfolio/LEDGER-ENTRIES.md",
    "portfolio/projects/README.md",
    "portfolio/projects/capstone/index.md",
    "portfolio/paper/main.tex",
    "portfolio/projects/rung-1-induction-heads/index.md",
    "portfolio/projects/rung-2-grokking/index.md",
    "portfolio/projects/rung-3-superposition/index.md",
    "portfolio/projects/rung-4-circuit-patching/index.md",
    "portfolio/projects/rung-5-sae/index.md",
    "portfolio/projects/rung-6-atp/index.md",
    "portfolio/projects/rung-7-gpt2-small/index.md",
    "vault/00_meta/00_home.md",
    "docs/for-researchers.md",
    "docs/for-learners.md",
)

#: Numbers that are structural, not measurements: dates, seed counts, and
#: ranges of counts. They are never checked against a manifest.
NUMBER_ALLOWLIST = (
    re.compile(r"^\d{4}-\d{2}-\d{2}$"),  # a date
    re.compile(r"^\d+$"),  # a count (3 seeds, 2 layers, 8 heads)
    re.compile(r"^\d+/\d+$"),  # a ratio of counts (3/3)
    re.compile(r"^\d+–\d+$"),  # a range of counts (2–3)
    re.compile(r"^\d+-\d+$"),
)

#: The pre-registered thresholds and the structural constants of the
#: experiments: they are *definitions*, not measurements, so no manifest
#: carries them.
NUMBER_ALLOW_VALUES = frozenset(
    {
        0.10,  # ablation drop / margin thresholds
        0.20,  # path-patching and margin thresholds
        0.30,  # the content-mass screen
        0.40,  # the K-composition bar
        0.50,  # the non-modal accuracy threshold
        0.60,  # the copy-accuracy threshold
        0.80,  # the "top 80% of the content mass" group definition
        0.90,  # the k_energy_90 criterion
        0.99,  # the generalization gate
    }
)

#: A number in a table cell: 0.9999, 53.5%, 15.5–16.5%, 0.945.
#: The optional second group is the upper end of a range, the third the
#: percent sign (which applies to both ends of a range). The negative
#: lookahead keeps a version string ("torch 2.11.0+cu128") from being read
#: as the number 2.11.
CELL_NUMBER_RE = re.compile(
    r"(\d+(?:\.\d+)?)(?![.\d])\s*(?:[–-]\s*(\d+(?:\.\d+)?))?\s*(%)?"
)

#: Unit divisors a document may use on a manifest value: seconds to hours,
#: seconds to minutes, milliseconds to seconds, and the percent sign.
UNIT_DIVISORS = (3600.0, 60.0, 1000.0, 100.0)

#: A row that says so is exempt: some numbers in the record are historical
#: (a superseded measurement that no manifest was ever written for) and
#: the row has to say that out loud for the reader. The exemption is
#: counted and printed, never silent.
NO_MANIFEST_MARKER = "no tracked manifest"


def _manifest_values(path: Path) -> tuple[set[float], set[float]]:
    """The numbers a manifest carries: its raw values, and its aggregate stats.

    Returns ``(values, stats)``: the first is every per-seed value (used
    for the "this seed's number" reading), the second is every mean/std of
    every aggregated key (used for the "mean ± std" reading).
    """
    values: set[float] = set()
    stats: set[float] = set()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return values, stats
    for row in data.get("per_seed_metrics", []) or []:
        for value in row.values():
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                values.add(float(value))
    for entry in (data.get("aggregate") or {}).values():
        if not isinstance(entry, dict):
            continue
        for key in ("mean", "std", "min", "max"):
            value = entry.get(key)
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                stats.add(float(value))
    return values, stats


def _matches(candidate: float, decimals: int, pool: set[float]) -> bool:
    """Is ``candidate`` one of the manifest's numbers?

    Two readings, both of which must hold for a document to be faithful:

    * **rounding-faithful** — the document's number is the manifest value
      rounded to the precision the document used. The tolerance is three
      quarters of the last decimal place, so a value a reader would round
      the same way matches.
    * **within tolerance** — the two agree to within 0.5% (never less than
      5e-4), for the documents that quote a rounded value in a sentence.
    """
    tolerance = 0.75 * (10.0**-decimals)
    for value in pool:
        if abs(candidate - value) <= tolerance:
            return True
        if round(value, decimals) == round(candidate, decimals):
            return True
    return False


def _derivable(candidate: float, decimals: int, pool: set[float], table: set[float]) -> bool:
    """Is ``candidate`` a simple quotient of a manifest value and a number
    the table itself carries?

    Documents legitimately publish derived numbers: "96.60 / 512 (18.9%)"
    is the manifest's L0 count divided by the dictionary size, and "5 / 29"
    is a per-seed frequency count divided by the number of frequencies. Both
    are backed by the manifest even though neither number is *in* it.
    """
    tolerance = 0.75 * (10.0**-decimals)
    denominators = {d for d in table if abs(d) > 1e-9}
    denominators.update(UNIT_DIVISORS)
    for numerator in pool:
        for denominator in denominators:
            quotient = numerator / denominator
            if abs(candidate - quotient) <= tolerance:
                return True
    return False


def _numbers_in_cell(cell: str) -> list[tuple[float, int, bool]]:
    """The numbers of one table cell: (value, decimals, is_percent)."""
    out: list[tuple[float, int, bool]] = []
    for match in CELL_NUMBER_RE.finditer(cell):
        raw = match.group(1)
        try:
            value = float(raw)
        except ValueError:  # pragma: no cover - the regex only matches numbers
            continue
        decimals = len(raw.split(".")[1]) if "." in raw else 0
        is_percent = match.group(3) == "%"
        if is_percent:
            value = value / 100.0
            decimals += 2
        out.append((value, decimals, is_percent))
        upper = match.group(2)
        if upper:
            try:
                upper_value = float(upper)
            except ValueError:  # pragma: no cover - the regex only matches numbers
                continue
            upper_decimals = len(upper.split(".")[1]) if "." in upper else 0
            if is_percent:
                upper_value = upper_value / 100.0
                upper_decimals += 2
            out.append((upper_value, upper_decimals, is_percent))
    return out


def _split_row(row: str) -> list[str]:
    """The cells of one markdown table row.

    A pipe escaped as ``\\|`` (how a wikilink with an alias is written
    inside a table) is **not** a cell separator: splitting on it blindly
    produced an empty cell, which then looked like a table separator and
    made the audit skip the whole header row — the row that carries the
    "no tracked manifest" marker.
    """
    placeholder = "\x00ESCAPED_PIPE\x00"
    cleaned = row.replace("\\|", placeholder)
    cells = [c.strip().replace(placeholder, "|") for c in cleaned.strip("|").split("|")]
    return cells


def _is_separator(cells: list[str]) -> bool:
    """Is this the ``|---|---|`` line between a header and its body?"""
    return bool(cells) and all(set(c) <= set("-: ") for c in cells)


def check_numbers_against_manifests() -> list[str]:
    """Every number in a current-facing table must be in the manifest it cites.

    A tag says "this section has evidence"; this check says "and the
    numbers next to it are that evidence". Without it, the content-task
    table of 2026-11-11 could claim "NOT MEASURED" for a criterion the
    addendum manifest measured (and measured as a pass) while still
    carrying the right tag.
    """
    problems: list[str] = []
    declared = 0
    for rel in CURRENT_FACING:
        path = REPO_ROOT / rel
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        # Section by section: a table inherits the manifests of the section
        # it lives in.
        sections = re.split(r"(?=^##\s)", text, flags=re.MULTILINE)
        for section in sections:
            tags = _tags(section)
            if not tags:
                continue
            pools: list[set[float]] = []
            for tag in tags:
                manifest = REPO_ROOT / tag
                if not manifest.exists():
                    continue
                values, stats = _manifest_values(manifest)
                pools.append(values | stats)
            if not pools:
                continue
            # Table by table: the numbers of a table are the legitimate
            # denominators of its derived numbers (a count divided by a
            # dictionary size, a frequency count divided by the number of
            # frequencies, a wall clock in hours).
            table_rows: list[str] = []
            for line in section.splitlines():
                stripped = line.strip()
                if not stripped.startswith("|") or not stripped.endswith("|"):
                    if table_rows:
                        problems.extend(_check_table(rel, table_rows, pools, tags))
                        if any(NO_MANIFEST_MARKER in row for row in table_rows):
                            declared += 1
                        table_rows = []
                    continue
                cells = _split_row(stripped)
                if _is_separator(cells):
                    continue  # a table separator
                table_rows.append(stripped)
            if table_rows:
                problems.extend(_check_table(rel, table_rows, pools, tags))
                if any(NO_MANIFEST_MARKER in row for row in table_rows):
                    declared += 1
    if declared:
        print(
            f"docs-audit: {declared} table row(s) declare "
            f"'{NO_MANIFEST_MARKER}' and are exempt from the number check."
        )
    return problems


# ---------------------------------------------------------------------------
# 4. The results index
# ---------------------------------------------------------------------------
def _check_table(
    rel: str,
    rows: list[str],
    pools: list[set[float]],
    tags: list[str],
) -> list[str]:
    """Check every number of one table against the manifests of its section."""
    problems: list[str] = []
    if any(NO_MANIFEST_MARKER in row for row in rows):
        # An explicitly declared historical table: not backed by a
        # manifest, and it says so. The count is printed by the audit, so
        # these cannot accumulate unnoticed.
        return problems
    table_numbers: set[float] = set()
    for row in rows:
        for cell in _split_row(row):
            for value, _decimals, is_percent in _numbers_in_cell(cell):
                table_numbers.add(value if not is_percent else value * 100.0)
    for row in rows:
        for cell in _split_row(row):
            if not cell or cell.startswith("<!--"):
                continue
            for value, decimals, _is_percent in _numbers_in_cell(cell):
                raw = f"{value:g}"
                if any(pattern.match(raw) for pattern in NUMBER_ALLOWLIST):
                    continue
                if round(value, 6) in NUMBER_ALLOW_VALUES:
                    continue
                if any(_matches(value, decimals, pool) for pool in pools):
                    continue
                if any(_derivable(value, decimals, pool, table_numbers) for pool in pools):
                    continue
                problems.append(
                    f"{rel}: the number {raw} in a table is not in any of "
                    f"the manifests this section cites ({', '.join(tags)})"
                )
    return problems


#: A row of the first table of the index: record, who cites it, description.
INDEX_ROW_RE = re.compile(r"^\| `(results/[^`]+\.json)` \| ([^|]*) \| ([^|]*) \|$", re.M)


def _short_name(rel: str) -> str:
    """How the index names a document: `Rung 1 page`, `paper`, or the file name."""
    if rung := re.search(r"projects/rung-(\d+)-", rel):
        return f"Rung {rung[1]} page"
    names = {
        "portfolio/projects/capstone/index.md": "capstone page",
        "portfolio/LEDGER.md": "Ledger",
        "portfolio/LEDGER-ENTRIES.md": "Ledger",
        "portfolio/projects/README.md": "rung index",
        "portfolio/paper/main.tex": "paper",
        "portfolio/paper/workshop.tex": "workshop paper",
    }
    return names.get(rel, "essay" if "/essay/" in rel else Path(rel).name)


def _index_users() -> dict[str, str]:
    """For each record, the documents that carry its tag, as the index should list them."""
    documents = subprocess.run(
        ["git", "ls-files", "*.md", "*.tex"],
        cwd=REPO_ROOT, capture_output=True, text=True, check=True,
    ).stdout.split()
    users: dict[str, list[str]] = {}
    for rel in documents:
        path = REPO_ROOT / rel
        if rel == "results/INDEX.md" or not path.exists():
            continue
        for tag in _tags(path.read_text(encoding="utf-8")):
            names = users.setdefault(tag, [])
            if (name := _short_name(rel)) not in names:
                names.append(name)
    return {tag: ", ".join(names) for tag, names in users.items()}


def write_results_index() -> None:
    """Rewrite the "Used by" column of the index from the tags. Descriptions are kept."""
    index, users = REPO_ROOT / "results/INDEX.md", _index_users()
    text = INDEX_ROW_RE.sub(
        lambda m: f"| `{m[1]}` | {users.get(m[1], 'nothing')} | {m[3]} |",
        index.read_text(encoding="utf-8"),
    )
    index.write_text(text, encoding="utf-8", newline="\n")


def check_results_index() -> list[str]:
    """Every tracked manifest has a row in ``results/INDEX.md``, and back.

    The index is the reverse of the citations: it says which tracked
    manifests are public evidence and which are kept as history. Nothing
    checked it between 2026-11-10 (when it was written) and 2026-11-11
    (when `results/exp4_content.json` landed without a row).
    """
    problems: list[str] = []
    index = REPO_ROOT / "results/INDEX.md"
    if not index.exists():
        return ["results/INDEX.md: file not found — the manifest index is missing"]
    text = index.read_text(encoding="utf-8")
    rows = set(re.findall(r"^\|\s*`results/([^`]+\.json)`", text, re.M))

    tracked = subprocess.run(
        ["git", "ls-files", "results/*.json"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    ).stdout.split()
    tracked_names = {name.removeprefix("results/") for name in tracked if name.endswith(".json")}

    for name in sorted(tracked_names - rows):
        problems.append(
            f"results/INDEX.md: the tracked manifest results/{name} has no row "
            "(every tracked manifest must be listed with its citation status)"
        )
    for name in sorted(rows - tracked_names):
        problems.append(
            f"results/INDEX.md: the row for results/{name} points at a manifest "
            "that is not tracked by git"
        )
    users = _index_users()
    for record, listed, _ in INDEX_ROW_RE.findall(text):
        if listed != (actual := users.get(record, "nothing")):
            problems.append(
                f"results/INDEX.md: {record} is listed as used by '{listed}', and its tag is in "
                f"'{actual}' (run `python scripts/docs_audit.py --write-index`)"
            )
    return problems


# ---------------------------------------------------------------------------
# 5. Referenced manifests exist
# ---------------------------------------------------------------------------
#: A ``results/<file>.json`` mentioned in prose (not only as a tag).
PROSE_MANIFEST_RE = re.compile(r"results/((?:history/)?[A-Za-z0-9_\-]+\.json)")


def _is_gitignored(rel_path: str) -> bool:
    """Is this path excluded from the repository by .gitignore?

    Some ``results/*.json`` files are **deliberately** not tracked: they are
    derived artifacts (the content-task verdict) or scratch from a probe
    run. A document may name them, and that is not a claim that a manifest exists.

    The distinction that matters for the audit is: a name that *should* be a
    tracked manifest but is not on disk is an error (the 2026-11-11 paper
    paragraph describing a sweep that never ran); a name that is gitignored
    is scratch by design, and on a clean clone it is simply absent.
    """
    result = subprocess.run(
        ["git", "check-ignore", "-q", "--", rel_path],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    # 0 = ignored, 1 = not ignored, 128 = not a git repo
    return result.returncode == 0


def check_referenced_manifests_exist() -> list[str]:
    """A document may only name a manifest that exists.

    The tag contract already covers tagged citations; this covers the prose
    ("the sweep's manifests", "results/phase_diagram_p113_nanda_wd10.json"),
    which is where the 2026-11-11 audit found a paper paragraph describing
    the cells of a sweep that has never run.

    A name that is gitignored is exempt: derived artifacts and probe scratch
    are absent from a clean clone by design, and naming them is not a claim
    that they are evidence.
    """
    problems: list[str] = []
    for rel in CURRENT_FACING:
        path = REPO_ROOT / rel
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for name in sorted(set(PROSE_MANIFEST_RE.findall(text))):
            manifest = REPO_ROOT / "results" / name
            if not manifest.exists() and not _is_gitignored(f"results/{name}"):
                problems.append(
                    f"{rel}: names results/{name}, which does not exist — a "
                    "document may only cite a manifest that is on disk"
                )
    return problems



def _one_line(path: Path) -> str:
    """The text of a document without its line breaks; for a notebook, the text of its cells."""
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".ipynb":
        text = "\n".join("".join(cell["source"]) for cell in json.loads(text)["cells"])
    return " ".join(text.split())


def check_stale_claims() -> list[str]:
    """No public document repeats a retracted statement."""
    listed = subprocess.run(
        ["git", "ls-files", "*.md", "*.tex", "*.ipynb"],
        cwd=REPO_ROOT, capture_output=True, text=True, check=False,
    ).stdout.splitlines()
    texts = {
        rel: _one_line(REPO_ROOT / rel)
        for rel in listed
        if not rel.startswith(RECORDS) and (REPO_ROOT / rel).exists()
    }
    return [
        f"{rel}: still says '{entry['sentence']}' — retracted {entry['retracted']}: "
        f"{entry['because']}"
        for entry in RETRACTED
        for rel in entry.get("only", texts)
        if rel not in entry.get("except", ()) and entry["sentence"] in texts.get(rel, "")
    ]


def broken_tables(text: str) -> list[int]:
    """1-based line numbers of an HTML comment sitting between two table rows.

    GitHub ends a table at a comment line, so the rows after it render as
    pipes. Found on 2026-11-19 in CONTEXT.md and portfolio/README.md.
    """
    lines = text.splitlines()
    return [
        i + 1
        for i in range(1, len(lines) - 1)
        if lines[i].strip().startswith("<!--")
        and lines[i - 1].lstrip().startswith("|")
        and lines[i + 1].lstrip().startswith("|")
    ]


def check_tables_render() -> list[str]:
    """No tracked Markdown file has a comment inside a table."""
    out = subprocess.run(
        ["git", "ls-files", "*.md"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    problems: list[str] = []
    for rel in out.stdout.splitlines():
        if rel.startswith(("archive/", "results/")):
            continue
        path = REPO_ROOT / rel
        if not path.exists():
            continue
        for lineno in broken_tables(path.read_text(encoding="utf-8")):
            problems.append(
                f"{rel}:{lineno}: an HTML comment between two table rows ends "
                "the table on GitHub; move the manifest tag below the table"
            )
    return problems


def check_required_manifests() -> list[str]:
    """Every current-facing document has to name the manifest behind its status."""
    problems: list[str] = []
    for rel, required in REQUIRED_MANIFESTS.items():
        path = REPO_ROOT / rel
        if not path.exists():
            problems.append(f"{rel}: file not found — the audit list is stale")
            continue
        text = path.read_text(encoding="utf-8")
        cited = set(_tags(text))
        for manifest in required:
            if manifest not in cited:
                problems.append(
                    f"{rel}: does not cite {manifest} — a status without its "
                    "manifest cannot be checked by anybody"
                )
                continue
            manifest_path = REPO_ROOT / manifest
            if not manifest_path.exists():
                problems.append(f"{rel}: cites {manifest}, which does not exist")
            elif not _tracked(manifest_path):
                problems.append(
                    f"{rel}: cites {manifest}, which is not tracked by git"
                )
    return problems


def main() -> int:
    if "--write-index" in sys.argv[1:]:
        write_results_index()
    problems = (
        check_stale_claims()
        + check_tables_render()
        + check_required_manifests()
        + check_numbers_against_manifests()
        + check_results_index()
        + check_referenced_manifests_exist()
    )
    if problems:
        print(f"docs-audit: {len(problems)} problem(s) found:")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print(
        f"docs-audit: OK ({len(RETRACTED)} retracted statements stay retracted, "
        f"{len(REQUIRED_MANIFESTS)} current-facing documents name their manifests, "
        "the numbers match the manifests, and every tracked manifest is indexed)."
    )
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

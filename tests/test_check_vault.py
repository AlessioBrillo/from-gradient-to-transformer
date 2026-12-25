"""Tests for the vault gate (scripts/check_vault.py).

CLAUDE.md has always declared "Every note links at least 2 other notes. No
orphan notes" and the tag schema `#phase/N`, `#type/lesson|exercise|proof|moc`,
`#state/review|consolidated`. Nothing enforced either rule, so 20 of 124 notes
were in violation and only 54% of files carried all three tags. The gate now
runs in CI; these tests pin its behaviour on synthetic trees so a checker bug
cannot silently disable the rule.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"

_spec = importlib.util.spec_from_file_location("check_vault", SCRIPTS / "check_vault.py")
check_vault = importlib.util.module_from_spec(_spec)
assert _spec.loader is not None
_spec.loader.exec_module(check_vault)


def _note(path: Path, body: str, fm: str | None = None) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = f"---\n{fm}\n---\n\n{body}" if fm is not None else body
    path.write_text(text, encoding="utf-8")
    return path


@pytest.fixture
def vault(tmp_path: Path) -> Path:
    """A minimal but complete two-phase vault."""
    (tmp_path / "vault" / "01_foundations" / "notes").mkdir(parents=True)
    (tmp_path / "vault" / "01_foundations" / "exercises").mkdir(parents=True)
    (tmp_path / "vault" / "01_foundations" / "proofs").mkdir(parents=True)
    (tmp_path / "vault" / "06_production_ai" / "notes").mkdir(parents=True)
    return tmp_path


def _run(root: Path) -> list[str]:
    problems: list[str] = []
    files = sorted(p for p in root.glob("vault/0[1-7]_*/*/*.md"))
    # Reuse the real file discovery against this synthetic root.
    files = []
    for phase in check_vault.PHASES:
        base = root / phase
        if not base.is_dir():
            continue
        for sub in check_vault.CONTENT_DIRS:
            d = base / sub
            if d.is_dir():
                files.extend(sorted(d.glob("*.md")))
        for name in check_vault.INDEX_FILES:
            f = base / name
            if f.is_file():
                files.append(f)
    # Patch REPO_ROOT so _phase_of / relative paths resolve inside the tmp tree.
    original = check_vault.REPO_ROOT
    check_vault.REPO_ROOT = root
    try:
        check_vault.check_link_degree(files, problems)
        check_vault.check_schema(files, problems)
        check_vault.check_moc_coverage(files, problems)
    finally:
        check_vault.REPO_ROOT = original
    return problems


def test_clean_vault_has_no_problems(vault: Path) -> None:
    _note(
        vault / "vault" / "01_foundations" / "notes" / "a.md",
        "See [[vault/01_foundations/notes/b|B]] and [[vault/01_foundations/notes/c|C]].",
        fm="tags: [type/lesson, phase/1, state/consolidated]",
    )
    _note(
        vault / "vault" / "01_foundations" / "notes" / "b.md",
        "See [[vault/01_foundations/notes/a|A]] and [[vault/01_foundations/notes/c|C]].",
        fm="tags: [type/lesson, phase/1, state/consolidated]",
    )
    _note(
        vault / "vault" / "01_foundations" / "notes" / "c.md",
        "See [[vault/01_foundations/notes/a|A]] and [[vault/01_foundations/notes/b|B]].",
        fm="tags: [type/lesson, phase/1, state/consolidated]",
    )
    moc = "---\ntags: [type/moc, phase/1, state/consolidated]\n---\n\n" + (
        "- [[vault/01_foundations/notes/a|A]]\n"
        "- [[vault/01_foundations/notes/b|B]]\n"
        "- [[vault/01_foundations/notes/c|C]]\n"
    )
    (vault / "vault" / "01_foundations" / "_MOC.md").write_text(moc, encoding="utf-8")

    assert _run(vault) == []


def test_note_with_too_few_links_is_flagged(vault: Path) -> None:
    _note(
        vault / "vault" / "01_foundations" / "notes" / "orphan.md",
        "Only one link: [[vault/01_foundations/notes/other|Other]].",
        fm="tags: [type/lesson, phase/1, state/consolidated]",
    )
    problems = _run(vault)
    assert any("orphan.md" in p and "outbound wikilink" in p for p in problems)


def test_index_files_are_exempt_from_link_degree(vault: Path) -> None:
    """A MOC points at notes; it is not required to be pointed at from them."""
    _note(
        vault / "vault" / "01_foundations" / "_MOC.md",
        "No links at all.",
        fm="tags: [type/moc, phase/1, state/consolidated]",
    )
    problems = _run(vault)
    assert not any("_MOC.md" in p and "outbound wikilink" in p for p in problems)


def test_missing_state_tag_is_flagged(vault: Path) -> None:
    _note(
        vault / "vault" / "01_foundations" / "notes" / "stateless.md",
        "Links [[vault/01_foundations/notes/x|X]] and [[vault/01_foundations/notes/y|Y]].",
        fm="tags: [type/lesson, phase/1]",
    )
    problems = _run(vault)
    assert any("stateless.md" in p and "state/" in p for p in problems)


def test_bare_type_tag_is_flagged(vault: Path) -> None:
    """`note` / `moc` / `proof` bare tags are not the canonical `type/*` form."""
    _note(
        vault / "vault" / "01_foundations" / "notes" / "bare.md",
        "Links [[vault/01_foundations/notes/x|X]] and [[vault/01_foundations/notes/y|Y]].",
        fm="tags: [note, phase/1, state/consolidated]",
    )
    problems = _run(vault)
    assert any("bare.md" in p and "type/" in p for p in problems)


def test_phase_tag_mismatch_is_flagged(vault: Path) -> None:
    _note(
        vault / "vault" / "06_production_ai" / "notes" / "misfiled.md",
        "Links [[vault/06_production_ai/notes/x|X]] and [[vault/06_production_ai/notes/y|Y]].",
        fm="tags: [type/lesson, phase/7, state/review]",
    )
    problems = _run(vault)
    assert any("misfiled.md" in p and "Mis-filed" in p for p in problems)


def test_phase_seven_tag_is_accepted_in_capstone(vault: Path) -> None:
    """07_capstone notes legitimately carry phase/7."""
    cap = vault / "vault" / "07_capstone" / "notes"
    cap.mkdir(parents=True, exist_ok=True)
    _note(
        cap / "ok.md",
        "Links [[vault/07_capstone/notes/x|X]] and [[vault/07_capstone/notes/y|Y]].",
        fm="tags: [type/lesson, phase/7, state/review]",
    )
    problems = _run(vault)
    assert not any("ok.md" in p and "mis-filed" in p for p in problems)


def test_unindexed_note_is_flagged(vault: Path) -> None:
    _note(
        vault / "vault" / "01_foundations" / "notes" / "hidden.md",
        "Links [[vault/01_foundations/notes/a|A]] and [[vault/01_foundations/notes/b|B]].",
        fm="tags: [type/lesson, phase/1, state/consolidated]",
    )
    (vault / "vault" / "01_foundations" / "_MOC.md").write_text(
        "---\ntags: [type/moc, phase/1, state/consolidated]\n---\n\nNothing indexed.\n",
        encoding="utf-8",
    )
    problems = _run(vault)
    assert any("_MOC.md" in p and "hidden.md" in p for p in problems)


def test_moc_accepts_both_wikilink_and_plain_path_forms(vault: Path) -> None:
    _note(
        vault / "vault" / "01_foundations" / "notes" / "bylink.md",
        "Links [[vault/01_foundations/notes/bypath|ByPath]] and "
        "[[vault/01_foundations/notes/c|C]].",
        fm="tags: [type/lesson, phase/1, state/consolidated]",
    )
    _note(
        vault / "vault" / "01_foundations" / "notes" / "bypath.md",
        "Links [[vault/01_foundations/notes/bylink|ByLink]] and "
        "[[vault/01_foundations/notes/c|C]].",
        fm="tags: [type/lesson, phase/1, state/consolidated]",
    )
    (vault / "vault" / "01_foundations" / "_MOC.md").write_text(
        "---\ntags: [type/moc, phase/1, state/consolidated]\n---\n\n"
        "- [[vault/01_foundations/notes/bylink|By Link]]\n"
        "- notes/bypath.md\n",
        encoding="utf-8",
    )
    problems = _run(vault)
    assert not any("bylink.md" in p or "bypath.md" in p for p in problems)


def test_missing_frontmatter_is_flagged(vault: Path) -> None:
    bare = vault / "vault" / "01_foundations" / "notes" / "bare_file.md"
    _note(bare, "Links [[a|A]] and [[b|B]].")
    problems = _run(vault)
    assert any("bare_file.md" in p and "frontmatter" in p for p in problems)


# ---------------------------------------------------------------------------
# Skill evidence: the skill tree's own rule, enforced
# ---------------------------------------------------------------------------
def _evidence_vault(root: Path, checklist: str) -> list[str]:
    for sub, name in (("exercises", "ex-01"), ("proofs", "pf-01")):
        _note(root / "vault" / "01_foundations" / sub / f"{name}.md", "x", fm="tags: [phase/1]")
    (root / "vault" / "01_foundations" / "checklist.md").write_text(checklist, encoding="utf-8")
    problems: list[str] = []
    check_vault.check_skill_evidence(root, problems)
    return problems


def test_a_checked_skill_with_exercise_and_proof_passes(vault: Path) -> None:
    item = (
        "- [x] Skill — exercise: [[vault/01_foundations/exercises/ex-01]]; "
        "proof: [[vault/01_foundations/proofs/pf-01]]\n"
    )
    assert _evidence_vault(vault, item) == []


def test_a_checked_skill_with_a_note_only_is_flagged(vault: Path) -> None:
    problems = _evidence_vault(vault, "- [x] Skill — note: [[vault/01_foundations/notes/n]]\n")
    assert len(problems) == 1 and "exercise or proof" in problems[0]


def test_a_checked_skill_missing_only_the_proof_says_so(vault: Path) -> None:
    item = "- [x] Skill — exercise: [[vault/01_foundations/exercises/ex-01]]\n"
    problems = _evidence_vault(vault, item)
    assert len(problems) == 1 and "links no existing proof" in problems[0]


def test_a_link_to_a_file_that_does_not_exist_is_not_evidence(vault: Path) -> None:
    item = (
        "- [x] Skill — exercise: [[vault/01_foundations/exercises/nope]]; "
        "proof: [[vault/01_foundations/proofs/pf-01]]\n"
    )
    assert "exercise" in _evidence_vault(vault, item)[0]


def test_evidence_on_a_continuation_line_counts(vault: Path) -> None:
    item = (
        "- [x] Skill\n  exercise: [[vault/01_foundations/exercises/ex-01]],\n"
        "  proof: [[vault/01_foundations/proofs/pf-01]]\n"
    )
    assert _evidence_vault(vault, item) == []


def test_a_manifest_is_evidence_for_a_research_item(vault: Path) -> None:
    (vault / "results").mkdir()
    (vault / "results" / "run.json").write_text("{}", encoding="utf-8")
    assert _evidence_vault(vault, "- [x] Reproduced it — `results/run.json`\n") == []


def test_a_gate_line_needs_only_the_proof(vault: Path) -> None:
    gate = "- [x] **Proof passed** → next. (gate proof: [[vault/01_foundations/proofs/pf-01]])\n"
    assert _evidence_vault(vault, gate) == []


def test_unchecked_and_studied_items_are_not_flagged(vault: Path) -> None:
    assert _evidence_vault(vault, "- [ ] todo\n- [~] studied, not verified\n") == []


def test_a_descoped_item_must_say_why(vault: Path) -> None:
    assert _evidence_vault(vault, "- [-] quietly dropped\n")[0].endswith("`descoped` and why.")
    assert _evidence_vault(vault, "- [-] dropped (descoped 2026-10-11: no need)\n") == []


def test_a_directory_named_in_backticks_is_not_a_deliverable(vault: Path) -> None:
    """Only a file evidences a deliverable; `portfolio/` alone must not pass an item."""
    (vault / "portfolio").mkdir()
    problems = _evidence_vault(vault, "- [x] Wrote it - `portfolio/`\n")
    assert len(problems) == 1


def test_an_existing_deliverable_file_is_evidence(vault: Path) -> None:
    (vault / "portfolio").mkdir()
    (vault / "portfolio" / "paper.tex").write_text("x", encoding="utf-8")
    assert _evidence_vault(vault, "- [x] Wrote it - `portfolio/paper.tex`\n") == []


# ---------------------------------------------------------------------------
# Authorship: who wrote the exercise or proof behind a checked skill
# ---------------------------------------------------------------------------
_ITEM = (
    "- [x] Skill — exercise: [[vault/01_foundations/exercises/ex-01]]; "
    "proof: [[vault/01_foundations/proofs/pf-01]]\n"
)


def _authorship_vault(root: Path, ex: str | None, pf: str | None, strict: bool) -> list[str]:
    for sub, name, who in (("exercises", "ex-01", ex), ("proofs", "pf-01", pf)):
        fm = "tags: [phase/1]" + (f"\nauthorship: {who}" if who else "")
        _note(root / "vault" / "01_foundations" / sub / f"{name}.md", "x", fm=fm)
    (root / "vault" / "01_foundations" / "checklist.md").write_text(_ITEM, encoding="utf-8")
    files = sorted(root.glob("vault/01_foundations/*/*.md"))
    problems: list[str] = []
    check_vault.check_authorship(files, problems, root, strict)
    if strict:
        check_vault.check_checked_skills_are_human(root, problems)
    return problems


def test_a_missing_authorship_label_is_only_counted_by_default(vault: Path) -> None:
    assert _authorship_vault(vault, None, None, strict=False) == []


def test_a_missing_authorship_label_is_an_error_when_required(vault: Path) -> None:
    problems = _authorship_vault(vault, None, None, strict=True)
    assert any("no `authorship`" in p for p in problems)


def test_an_invalid_authorship_value_is_always_an_error(vault: Path) -> None:
    problems = _authorship_vault(vault, "me", "user", strict=False)
    assert len(problems) == 1 and "not one of" in problems[0]


def test_a_checked_skill_covered_only_by_claude_files_is_flagged(vault: Path) -> None:
    problems = _authorship_vault(vault, "claude", "claude", strict=True)
    assert len(problems) == 1 and "user or co" in problems[0]


def test_one_human_file_is_enough_for_a_checked_skill(vault: Path) -> None:
    assert _authorship_vault(vault, "claude", "co", strict=True) == []


def test_a_state_field_that_disagrees_with_its_tag_is_flagged(vault: Path) -> None:
    """A lost line break turned `state: consolidated` into `consolidatedskill: ...`."""
    tags = "tags: [type/lesson, phase/1, state/review]\nstate: "
    path = vault / "vault" / "01_foundations" / "notes" / "a.md"
    _note(path, "x", fm=tags + "review")
    assert not any("does not match its state/ tag" in p for p in _run(vault))
    _note(path, "x", fm=tags + "reviewskill: x")
    assert any("does not match its state/ tag" in p for p in _run(vault))

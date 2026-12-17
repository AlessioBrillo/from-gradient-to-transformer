"""CI workflow wiring guards.

Issue #171 was "the paper never reaches the site": `pages.yml` built the
site without ever compiling `portfolio/paper/main.tex`, and
`build_site.py` copies the PDF to the site only when it exists — so the
live site shipped no paper, silently, for the repo's entire public life.
`paper-check` in the Woodpecker gate compiles it, but ships nothing.

These tests pin the wiring, because the failure mode of that class of bug
is silence: every step succeeds, and the artifact is simply absent.
"""

from __future__ import annotations

import fnmatch
from pathlib import Path

import yaml

from scripts.build_site import PUBLISHED_GLOBS

REPO_ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = REPO_ROOT / ".github" / "workflows"


def _steps(workflow: str) -> list[dict]:
    data = yaml.safe_load((WORKFLOWS / workflow).read_text(encoding="utf-8"))
    return list(data["jobs"]["build"]["steps"])


def _step_names(workflow: str) -> list[str]:
    return [s.get("name", s.get("uses", "?")) for s in _steps(workflow)]




class TestPagesDeploysThePaper:
    def test_pages_compiles_latex_before_building_site(self) -> None:
        names = _step_names("pages.yml")
        compile_idx = next(
            (i for i, n in enumerate(names) if "LaTeX" in n or "paper" in n.lower()), None
        )
        build_idx = next(
            (i for i, n in enumerate(names) if "Build site" in n), None
        )
        assert compile_idx is not None, (
            f"pages.yml has no LaTeX compile step; steps: {names}"
        )
        assert build_idx is not None, f"pages.yml lost its build step: {names}"
        assert compile_idx < build_idx, (
            "the paper must be compiled BEFORE build_site.py copies it"
        )

    def test_pages_verifies_the_pdf_reached_the_site(self) -> None:
        """The assertion step is the difference between 'compiled' and
        'shipped' — the original bug had neither."""
        text = (WORKFLOWS / "pages.yml").read_text(encoding="utf-8")
        assert "_site/paper.pdf" in text, (
            "pages.yml never asserts the compiled paper reached the site"
        )

    def test_pages_triggers_on_paper_sources(self) -> None:
        data = yaml.safe_load((WORKFLOWS / "pages.yml").read_text(encoding="utf-8"))
        # portfolio/** already covers portfolio/paper/**, but the paper path
        # must not have been dropped from a narrower filter.
        push_paths = data[True]["push"]["paths"]  # 'on:' parses as True
        assert any(p.startswith("portfolio") for p in push_paths)

    def test_pages_path_filter_covers_every_published_file(self) -> None:
        data = yaml.safe_load((WORKFLOWS / "pages.yml").read_text(encoding="utf-8"))
        push_paths = data[True]["push"]["paths"]  # 'on:' parses as True

        def covered(rel: str) -> bool:
            for pattern in push_paths:
                if pattern.endswith("/**"):
                    if rel.startswith(pattern[:-2]):
                        return True
                elif fnmatch.fnmatchcase(rel, pattern):
                    return True
            return False

        published = [
            p.relative_to(REPO_ROOT).as_posix()
            for pattern in PUBLISHED_GLOBS
            for p in sorted(REPO_ROOT.glob(pattern))
        ]
        missing = [p for p in published if not covered(p)]
        assert missing == [], f"pages.yml path filter misses {missing}"
        assert covered("portfolio/explorer/index.html")
        assert ".github/workflows/pages.yml" in push_paths
        assert "CITATION.cff" in push_paths


class TestPaperCheck:
    def test_paper_check_guards_empty_bibliography(self) -> None:
        text = (REPO_ROOT / "Makefile").read_text(encoding="utf-8")
        assert "the bibliography is empty" in text, (
            "the paper-check target lost its empty-bibliography guard"
        )

    def test_woodpecker_runs_paper_check(self) -> None:
        text = (REPO_ROOT / ".woodpecker" / "ci.yml").read_text(encoding="utf-8")
        assert "make paper-check" in text


class TestRecordChecksMirror:
    """GitHub Actions mirrors the record checks for visibility; it is not the gate."""

    def test_mirror_workflow_is_explicitly_informational(self) -> None:
        path = WORKFLOWS / "record-checks.yml"
        assert path.is_file()
        text = path.read_text(encoding="utf-8")
        assert "name: Record checks (mirror)" in text
        assert "not required and does not deploy" in text

    def test_mirror_runs_the_record_checks_on_prs_and_dev(self) -> None:
        data = yaml.safe_load((WORKFLOWS / "record-checks.yml").read_text(encoding="utf-8"))
        on = data[True]
        assert on["push"]["branches"] == ["dev", "main"]
        assert on["pull_request"]["branches"] == ["dev", "main"]
        steps = data["jobs"]["record-checks"]["steps"]
        runs = "\n".join(str(s.get("run", "")) for s in steps)
        for command in (
            "lint",
            "vault-check",
            "typecheck",
            "test-cov",
            "check-refs",
            "docs-audit",
            "markdown-lint",
            "verify",
        ):
            assert command in runs, command
        assert set(data["jobs"]) == {"record-checks"}
        assert data["permissions"] == {"contents": "read"}

    def test_pages_path_filter_covers_adr_pages(self) -> None:
        data = yaml.safe_load((WORKFLOWS / "pages.yml").read_text(encoding="utf-8"))
        push_paths = data[True]["push"]["paths"]
        assert "docs/adr/*.md" in push_paths


class TestReproductionTemplate:
    def test_reproduction_template_asks_for_command_commit_and_manifest(self) -> None:
        path = REPO_ROOT / ".github" / "ISSUE_TEMPLATE" / "04_reproduction.yml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert data["name"] == "Reproduction report"
        assert data["labels"] == ["reproduction"]
        fields = {
            item["id"]: item
            for item in data["body"]
            if item.get("type") != "markdown"
        }
        assert {"command", "outcome", "environment", "manifest"} <= set(fields)
        for required in ("command", "outcome", "environment"):
            assert fields[required]["validations"]["required"] is True
        for doc in (".github/CONTRIBUTING.md", "README.md"):
            text = (REPO_ROOT / doc).read_text(encoding="utf-8")
            assert "04_reproduction.yml" in text, doc


class TestDependabot:
    def test_transformers_major_updates_are_ignored(self) -> None:
        path = REPO_ROOT / ".github" / "dependabot.yml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        pip = next(u for u in data["updates"] if u["package-ecosystem"] == "pip")
        assert pip["target-branch"] == "dev"
        ignore = pip["ignore"]
        assert any(
            entry["dependency-name"] == "transformers"
            and "version-update:semver-major" in entry["update-types"]
            for entry in ignore
        )


class TestReleasePublishesPaper:
    def test_published_release_compiles_its_tag_and_uploads_pdf(self) -> None:
        data = yaml.safe_load((WORKFLOWS / "release.yml").read_text(encoding="utf-8"))
        assert data[True]["release"]["types"] == ["published"]
        assert data["permissions"]["contents"] == "write"
        steps = data["jobs"]["attach-paper"]["steps"]
        checkout = next(s for s in steps if s.get("uses", "").startswith("actions/checkout@"))
        assert "github.event.release.tag_name" in str(checkout["with"]["ref"])
        latex = [s for s in steps if s.get("uses", "").startswith("xu-cheng/latex-action@")]
        assert len(latex) == 1, "release.yml must use one pinned LaTeX action"
        assert latex[0]["with"]["latexmk_use_lualatex"] is True
        upload = next(s for s in steps if "gh release upload" in s.get("run", ""))
        assert "paper.pdf" in upload["run"] and "--clobber" in upload["run"]
        assert "GH_TOKEN" in upload["env"]

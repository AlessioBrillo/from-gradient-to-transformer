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


class TestPaperCheck:
    def test_paper_check_guards_empty_bibliography(self) -> None:
        text = (REPO_ROOT / "Makefile").read_text(encoding="utf-8")
        assert "the bibliography is empty" in text, (
            "the paper-check target lost its empty-bibliography guard"
        )

    def test_woodpecker_runs_paper_check(self) -> None:
        text = (REPO_ROOT / ".woodpecker" / "ci.yml").read_text(encoding="utf-8")
        assert "make paper-check" in text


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

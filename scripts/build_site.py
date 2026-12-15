#!/usr/bin/env python3
"""Render the public docs (README + portfolio) to a static site for GitHub Pages.

The site used to be the raw `portfolio/` folder: markdown files and no
index.html, so the public URL returned 404. Draft launch posts (threads,
space, walkthrough) and the premiere ledger are deliberately not published.
Links to repo files that are not part of the site point at GitHub.

Usage: uv run python scripts/build_site.py --out _site
"""

import argparse
import html
import os
import re
import shutil
from pathlib import Path

import markdown

REPO_URL = "https://github.com/AlessioBrillo/from-gradient-to-transformer"
PUBLISHED_GLOBS = [
    "README.md",
    "portfolio/README.md",
    "portfolio/RESULTS.md",
    "portfolio/LEDGER.md",
    "portfolio/model-card.md",
    "portfolio/projects/*/index.md",
    "portfolio/essay/*.md",
    "docs/for-*.md",
    "docs/audit-kit.md",
    "docs/journey.md",
]
FRONT_MATTER_RE = re.compile(r"\A---\n.*?\n---\n", re.DOTALL)
# The same manifest tag syntax checked by scripts/docs_audit.py. The tags stay in
# the markdown sources (the record checks read them there) but are removed from
# the rendered site: Python-Markdown splits a paragraph around an HTML comment,
# which used to turn the README's manifest list into a column of stray commas.
MANIFEST_TAG_RE = re.compile(r"<!--\s*manifest:\s*\S+\s*-->")
TOC_WORD_THRESHOLD = 3000
ATTR_RE = re.compile(r'(href|src)="([^"]+)"')
TITLE_RE = re.compile(r"^#\s+(.+)$", re.MULTILINE)
RESULTS_TABLE_RE = re.compile(r"(<h2[^>]*>Results</h2>.*?)<table>(.*?)</table>", re.DOTALL)
ROW_RE = re.compile(r"<tr>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*</tr>", re.DOTALL)
# Figure of each card on the home page, keyed by the rung label that opens the table row.
CARD_FIGURES = {
    "1 ": "exp4_attention_patterns.png",
    "1c": "exp8_pythia_formation.png",
    "2 ": "exp2_grokking_curve.png",
    "3 ": "exp3_phase_change.png",
    "4 ": "exp4_patching_results.png",
    "5 ": "exp5_sae_sweep.png",
    "6 ": "exp10_gpt2_atp.png",
}

PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
:root {{ --bg:#fff; --fg:#1b1f24; --muted:#59636e; --line:#d1d9e0;
  --link:#0969da; --code:#f6f8fa; }}
@media (prefers-color-scheme: dark) {{
  :root {{ --bg:#0d1117; --fg:#e6edf3; --muted:#9198a1; --line:#30363d;
    --link:#4493f8; --code:#161b22; }}
}}
body {{ background:var(--bg); color:var(--fg); font:16px/1.6 system-ui,sans-serif; margin:0; }}
main {{ max-width:860px; margin:0 auto; padding:24px 16px 64px; }}
nav {{ border-bottom:1px solid var(--line); padding:12px 16px; font-size:14px; }}
nav a {{ margin-right:16px; white-space:nowrap; line-height:2; }}
a {{ color:var(--link); }}
img {{ max-width:100%; height:auto; }}
table {{ border-collapse:collapse; display:block; overflow-x:auto; }}
th, td {{ border:1px solid var(--line); padding:6px 12px; }}
code, pre {{ background:var(--code); border-radius:6px; }}
code {{ padding:2px 5px; font-size:90%; }}
pre {{ padding:12px; overflow-x:auto; }} pre code {{ padding:0; }}
ul.cards {{ list-style:none; padding:0; display:grid; gap:16px;
  grid-template-columns:repeat(auto-fill,minmax(260px,1fr)); }}
ul.cards li {{ border:1px solid var(--line); border-radius:8px; padding:12px; }}
ul.cards h3 {{ margin:8px 0; font-size:16px; }}
ul.cards img {{ width:100%; height:150px; object-fit:contain; background:#fff; border-radius:4px; }}
ul.cards p {{ margin:8px 0; font-size:14px; }}
blockquote {{ margin:0; padding:0 16px; color:var(--muted); border-left:4px solid var(--line); }}
</style></head><body>
<nav><a href="{root}index.html">Home</a><a href="{root}portfolio/RESULTS.html">Results</a>
<a href="{root}portfolio/LEDGER.html">Ledger</a>
<a href="{root}explorer/index.html">Head explorer</a>
<a href="{root}paper.pdf">Paper (PDF)</a>
<a href="{root}docs/for-hiring.html">For hiring</a>
<a href="{root}docs/for-researchers.html">For researchers</a>
<a href="{root}docs/for-learners.html">For learners</a>
<a href="{root}docs/journey.html">Journey</a>
<a href="{root}docs/audit-kit.html">Audit kit</a>
<a href="{root}portfolio/essay/index.html">Essays</a>
<a href="{root}portfolio/model-card.html">Model card</a><a href="{repo}">GitHub</a>
<a href="{root}portfolio/projects/rung-1-induction-heads/index.html">Rung 1 prefix copying</a>
<a href="{root}portfolio/projects/rung-2-grokking/index.html">Rung 2 grokking</a>
<a href="{root}portfolio/projects/rung-3-superposition/index.html">Rung 3 superposition</a>
<a href="{root}portfolio/projects/rung-4-circuit-patching/index.html">Rung 4 circuits</a>
<a href="{root}portfolio/projects/rung-5-sae/index.html">Rung 5 SAE</a>
<a href="{root}portfolio/projects/rung-6-atp/index.html">Rung 6 attribution</a>
<a href="{root}portfolio/projects/rung-7-gpt2-small/index.html">Rung 7 GPT-2</a></nav>
<main>
{body}
</main></body></html>
"""


def out_path(md: Path) -> Path:
    """Site path for a published markdown file (README.md -> index.html)."""
    if md.name == "README.md":
        return md.with_name("index.html")
    return md.with_suffix(".html")


def rewrite_href(href: str, src: Path, published: set[Path], root: Path) -> str:
    """Rewrite one link found in `src` (a repo-relative path)."""
    if href.startswith(("http:", "https:", "mailto:", "#")):
        return href
    target, hash_, anchor = href.partition("#")
    resolved = Path(os.path.normpath((src.parent / target).as_posix()))
    if resolved in published:
        rel = os.path.relpath(out_path(resolved), out_path(src).parent).replace("\\", "/")
        return rel + (hash_ + anchor)
    if resolved.parts[:2] == ("portfolio", "figures"):
        return href  # figures are copied next to the pages
    if (root / resolved).exists():
        kind = "tree" if (root / resolved).is_dir() else "blob"
        return f"{REPO_URL}/{kind}/main/{resolved.as_posix()}" + (hash_ + anchor)
    return href


def results_cards(body: str) -> str:
    """Turn the home page's results table into cards. The text is the README's, so the
    record has one source and `docs-audit` keeps checking it."""

    def cards(table: re.Match[str]) -> str:
        items = []
        for name, question, status in ROW_RE.findall(table.group(2)):
            label = re.sub(r"<[^>]+>", "", name)
            figure = CARD_FIGURES.get(label[:2])
            image = (
                f'<img src="portfolio/figures/{figure}" alt="{html.escape(label)}" loading="lazy">'
                if figure
                else ""
            )
            items.append(
                f"<li>{image}<h3>{name}</h3><p><strong>{question}</strong></p><p>{status}</p></li>"
            )
        return f'{table.group(1)}<ul class="cards">{"".join(items)}</ul>'

    return RESULTS_TABLE_RE.sub(cards, body, count=1)


def _strip_manifest_tags(text: str) -> str:
    """Remove manifest comment tags without splitting a paragraph.

    Tags stay in the markdown sources for the record checks. A line that is only
    a tag disappears; a tag at the start of a line that carries trailing text
    (`, Rung 1`) merges that text back into the previous line, so a list like
    the README's reads as one sentence; inline tags are just removed.
    """
    out_lines: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            out_lines.append(line)
            continue
        if MANIFEST_TAG_RE.fullmatch(stripped):
            continue
        match = MANIFEST_TAG_RE.match(stripped)
        if match:
            rest = stripped[match.end() :].strip()
            if not rest:
                continue
            if out_lines and out_lines[-1].strip():
                previous = out_lines[-1].rstrip()
                if rest.startswith(",") and previous.endswith(","):
                    rest = rest[1:].lstrip()
                    if rest:
                        out_lines[-1] = previous + " " + rest
                elif rest[0] in ",.;:":
                    out_lines[-1] = previous + rest
                else:
                    out_lines[-1] = previous + " " + rest
            else:
                out_lines.append(rest)
            continue
        out_lines.append(MANIFEST_TAG_RE.sub("", line))
    return "\n".join(out_lines)


def github_slugify(value: str, separator: str) -> str:
    """GitHub's heading-anchor algorithm, so `#anchor` links work on both surfaces.

    Python-Markdown's default slugify collapses repeated hyphens; GitHub replaces
    each space with a hyphen and drops punctuation, which is why headings with an
    em dash get `--` in their anchors. The existing links in RESULTS.md depend on
    that convention.
    """
    value = value.strip().lower()
    value = re.sub(r"[^\w\s-]", "", value)
    return value.replace(" ", separator)


def _flatten_toc(tokens: list[dict[str, object]], depth: int = 0) -> list[str]:
    items: list[str] = []
    for token in tokens:
        level = int(token.get("level", 2))  # type: ignore[call-overload]
        if level <= 3:
            ident = html.escape(str(token["id"]))
            name = str(token["name"])
            items.append(f'<li class="toc-l{level}"><a href="#{ident}">{name}</a></li>')
        children = token.get("children")
        if isinstance(children, list) and children:
            items.extend(_flatten_toc(children, depth + 1))
    return items


def _render_toc(tokens: list[dict[str, object]]) -> str:
    items = _flatten_toc(tokens)
    if not items:
        return ""
    return (
        '<nav class="toc" aria-label="Table of contents">'
        '<p class="toc-title">Contents</p><ul>' + "".join(items) + "</ul></nav>"
    )


def _render(src: Path, published: set[Path], root: Path) -> str:
    raw = FRONT_MATTER_RE.sub("", (root / src).read_text(encoding="utf-8"))
    text = _strip_manifest_tags(raw)
    md = markdown.Markdown(
        extensions=["tables", "fenced_code", "sane_lists", "toc"],
        extension_configs={
            "toc": {"slugify": github_slugify, "permalink": False, "toc_depth": "2-3"}
        },
    )
    body = md.convert(text)
    if len(raw.split()) >= TOC_WORD_THRESHOLD and md.toc_tokens:
        toc = _render_toc(md.toc_tokens)
        if "</h1>" in body:
            body = body.replace("</h1>", f"</h1>\n{toc}", 1)
        else:
            body = toc + body
    body = ATTR_RE.sub(
        lambda m: f'{m.group(1)}="{html.escape(rewrite_href(m.group(2), src, published, root))}"',
        body,
    )
    if src == Path("README.md"):
        body = results_cards(body)
    title_match = TITLE_RE.search(text)
    title = title_match.group(1).strip() if title_match else src.stem
    depth = len(out_path(src).parent.parts)
    return PAGE.format(
        title=html.escape(title), body=body, root="../" * depth, repo=REPO_URL
    )


def validate_site(out: Path) -> list[str]:
    """Check every local link, image and anchor in the built site.

    GitHub Pages serves a 404 for a missing target, and a missing `#fragment`
    silently lands at the top of the page; neither fails the build. The paper
    PDF is exempt when it was not built locally: the Pages workflow asserts
    `_site/paper.pdf` explicitly before deploying.
    """
    problems: list[str] = []
    pages = sorted(out.rglob("*.html"))
    ids_by_page: dict[Path, set[str]] = {}
    for page in pages:
        text = page.read_text(encoding="utf-8")
        ids_by_page[page.resolve()] = set(re.findall(r'\bid="([^"]+)"', text))
    for page in pages:
        text = page.read_text(encoding="utf-8")
        rel_page = page.relative_to(out).as_posix()
        for attr, href in re.findall(r'\b(href|src)="([^"]+)"', text):
            if href.startswith(("http://", "https://", "mailto:", "data:", "javascript:")):
                continue
            path_part, _, fragment = href.partition("#")
            path_part = path_part.split("?", 1)[0]
            if not path_part:
                if fragment and fragment not in ids_by_page[page.resolve()]:
                    problems.append(f"{rel_page}: missing anchor #{fragment}")
                continue
            target = (page.parent / path_part).resolve()
            if not target.exists():
                if target == (out / "paper.pdf").resolve():
                    continue
                problems.append(f"{rel_page}: broken {attr} {href}")
                continue
            if fragment and target.suffix.lower() == ".html":
                if fragment not in ids_by_page.get(target, set()):
                    problems.append(f"{rel_page}: missing anchor {href}")
    return problems


def build_site(out: Path, root: Path = Path(".")) -> None:
    published = {
        p.relative_to(root) for pattern in PUBLISHED_GLOBS for p in sorted(root.glob(pattern))
    }
    for src in sorted(published):
        dest = out / out_path(src)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(_render(src, published, root), encoding="utf-8")
    figures = root / "portfolio" / "figures"
    if figures.exists():
        shutil.copytree(figures, out / "portfolio" / "figures", dirs_exist_ok=True)
    explorer = root / "portfolio" / "explorer"
    if explorer.exists():
        shutil.copytree(explorer, out / "explorer", dirs_exist_ok=True)
    pdf = root / "portfolio" / "paper" / "main.pdf"
    if pdf.exists():
        shutil.copy(pdf, out / "paper.pdf")
    (out / ".nojekyll").write_text("")
    problems = validate_site(out)
    if problems:
        raise ValueError(
            "site validation failed:\n" + "\n".join(f"  - {p}" for p in problems)
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("_site"))
    args = parser.parse_args()
    build_site(args.out)
    print(f"site written to {args.out}")


if __name__ == "__main__":
    main()

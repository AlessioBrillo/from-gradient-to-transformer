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
import json
import os
import re
import shutil
from pathlib import Path
from string import Template

import markdown

REPO_URL = "https://github.com/AlessioBrillo/from-gradient-to-transformer"
SITE_URL = "https://alessiobrillo.github.io/from-gradient-to-transformer/"
GITHUB_PROFILE_URL = "https://github.com/AlessioBrillo"
DISCUSSIONS_URL = f"{REPO_URL}/discussions"
ISSUES_URL = f"{REPO_URL}/issues"
OG_IMAGE_URL = f"{SITE_URL}portfolio/figures/og_card.png"
OG_IMAGE_ALT = (
    "From Gradient to Transformer to Circuit: research on small transformers, "
    "every number traced to a committed run manifest"
)
#: Descriptions for pages whose first prose paragraph is not a good summary.
#: They stay here rather than in YAML front matter because GitHub renders front
#: matter as a table at the top of the file; the docs pages are read on both
#: GitHub and the site.
DESCRIPTIONS = {
    "README.md": (
        "I train small transformers from scratch and reverse-engineer what they "
        "learn; every public number traces to a committed run manifest."
    ),
    "docs/for-researchers.md": (
        "What this repository reproduces, what it does not, and how to check any "
        "published number against the committed run manifest behind it."
    ),
    "docs/for-learners.md": (
        "A seven-phase study path from gradient descent to mechanistic "
        "interpretability: notes, exercises and proofs, published so you can follow it."
    ),
    "docs/adr/README.md": (
        "Index of the architecture decisions and pre-registrations behind each "
        "rung, with the historical process ledgers linked to the archive."
    ),
    "docs/adr/0031-closure.md": (
        "Freezes the micro-phase continuum-ledger process: ADR-0001 to ADR-0030 "
        "stay archived as historical records, and v1.0 work moves to GitHub Issues."
    ),
    "docs/adr/0032-induction-detector-and-the-positional-shortcut.md": (
        "Two facts, established on 2026-10-19 and 2026-10-20, that change what "
        "this repository can claim about Rung 1."
    ),
    "docs/adr/0033-content-based-induction-task.md": (
        "Why the induction claim needs a task without the fixed-offset shortcut, "
        "and the content-based task that removes it."
    ),
    "docs/adr/0033-variable-distance-preregistration.md": (
        "The frozen task, thresholds and decision rule of the variable-distance copying test, with "
        "its dated amendments."
    ),
    "docs/adr/0034-gpt2-small-real-model-test.md": (
        "Pre-registers the test of the hand-written instrumentation on GPT-2 small, "
        "with the pass and fail criteria frozen before the run."
    ),
    "docs/adr/0035-gpt2-mean-ablation-and-direct-path-patching.md": (
        "Re-asks the two failed GPT-2 small stages with mean ablation, and measures "
        "the direct path of the name movers."
    ),
    "docs/adr/0036-sae-dictionary-size-sweep.md": (
        "Pre-registers a sparse-autoencoder dictionary-size sweep: can a smaller "
        "dictionary remove the dead features of the Rung 5 SAE?"
    ),
    "docs/adr/0037-pythia-induction-formation.md": (
        "Asks when induction heads form during Pythia-70m training, and whether "
        "they match by content rather than a fixed offset."
    ),
    "docs/adr/0038-sae-sweep-seeds.md": (
        "Repeats the ADR-0036 dictionary-size sweep on two more SAE seeds to test "
        "whether the verdicts hold across seeds."
    ),
    "docs/adr/0039-pythia-induction-head-ablation.md": (
        "Tests whether the induction head found in Pythia-70m is causally used, "
        "by mean-ablating it and comparing against random heads."
    ),
    "docs/adr/0040-gpt2-attribution-patching.md": (
        "Pre-registers attribution patching against exact activation patching on "
        "GPT-2 small: does one pass rank every head the same way?"
    ),
    "docs/adr/0041-sae-sweep-checkpoints.md": (
        "Repeats the ADR-0036 dictionary-size sweep on two more source checkpoints "
        "to test whether the right dictionary size depends on the model."
    ),
    "docs/adr/0042-gpt2-l9h6-direct-vs-indirect.md": (
        "Explains why GPT-2 small's L9H6 is a name mover by direct path but not "
        "under full network patching."
    ),
    "docs/adr/0043-sae-dead-feature-resampling.md": (
        "Asks whether resampling dead features rescues the 64-feature dictionary "
        "on the source model where it failed."
    ),
    "docs/adr/0044-grokking-restricted-excluded-loss.md": (
        "Asks whether the Fourier circuit of the grokking model forms before "
        "validation accuracy jumps, using restricted and excluded loss."
    ),
    "docs/adr/0045-sae-loss-recovered-and-pca-baseline.md": (
        "Asks whether the SAE reconstruction preserves the model's behaviour "
        "and whether it beats a PCA with as many active directions."
    ),
    "docs/adr/0046-gpt2-name-mover-self-repair.md": (
        "Asks whether the direct effect of the name movers is compensated "
        "downstream, against unnamed control heads."
    ),
    "docs/adr/0047-capstone-memorizes-or-never-fits.md": (
        "Asks whether the joint capstone model memorizes modular addition or "
        "never fits it, from its committed checkpoints."
    ),
    "docs/adr/0049-sae-feature-interpretation.md": (
        "Asks whether the features of a sparse autoencoder stand for a token or a position, "
        "and more often than principal components do."
    ),
    "docs/adr/0050-capstone-weight-decay-or-interference.md": (
        "Asks whether weight decay or the second task keeps the joint capstone model "
        "from generalizing, with a two by two of training runs."
    ),
    "docs/adr/0051-content-copy-two-algorithms.md": (
        "Asks which input of the second layer carries a content-based copy, by cutting "
        "the query, the key and the value one at a time."
    ),
    "docs/adr/0052-circuit-census.md": (
        "Trains many copies of one small model and counts how often each circuit carries "
        "the same content-based copy."
    ),
    "docs/adr/0053-capstone-causal-frequencies.md": (
        "Asks whether the joint model that learned modular addition uses a few frequencies, "
        "by removing them instead of counting their energy."
    ),
    "docs/adr/0054-selfrepair-sources.md": (
        "Splits the hidden part of the name movers' effect in GPT-2 small, with no remainder, "
        "into later heads, later MLPs and the final LayerNorm."
    ),
    "docs/adr/0055-sae-features-and-the-copied-token.md": (
        "Asks whether the features of a sparse autoencoder follow the token the model is about "
        "to copy, the label an earlier test left out."
    ),
    "docs/adr/0056-what-decides-the-circuit.md": (
        "Pre-registration: 120 models, twelve initial weights by ten data streams, to ask which "
        "of the two decides how a model copies."
    ),
    "docs/adr/0057-weight-decay-and-the-drift.md": (
        "Pre-registration: thirty twins trained without weight decay, to ask whether decay makes "
        "a circuit move while the behaviour stays."
    ),
    "docs/adr/0058-decay-on-a-settled-circuit.md": (
        "Pre-registration: 28 trained models continued with and without weight decay from the "
        "same weights, to ask whether decay moves a circuit that has formed."
    ),
    "docs/adr/0059-weights-marked-dirty-by-their-own-logs.md": (
        "Fixes, before the check, when two files of weights marked dirty by the run's own logs "
        "may be used."
    ),
    "portfolio/RESULTS.md": (
        "Thesis: interpretability measurements go wrong in a few recurring ways, and small "
        "models let you catch them. The status of every result."
    ),
    "portfolio/LEDGER.md": (
        "What went wrong in this repository, sorted by kind of mistake, with the habit that "
        "catches each and an index of every correction."
    ),
    "portfolio/LEDGER-ENTRIES.md": (
        "Every audit that caught a real problem in this repository, newest first, "
        "with what was wrong and what changed in the record."
    ),
    "portfolio/essay/five-times-the-measurement-was-wrong.md": (
        "Five false conclusions about small transformers. The model was fine each time; "
        "the instrument was wrong, and the output looked like a finding."
    ),
    "portfolio/essay/a-test-that-encodes-the-bug.md": (
        "A stable public number about induction heads was a statement about the "
        "detector, not the model: how a test encoded the bug."
    ),
    "portfolio/essay/the-metric-that-called-a-circuit-dense.md": (
        "A metric called a sparse Fourier circuit dense: the accuracy was real, the "
        "verdict was the metric's, and a known-answer test showed why."
    ),
    "portfolio/essay/what-a-seed-pins.md": (
        "A run reports seed = 1; this essay asks what that pins, and why it took a "
        "fix to pin the model's starting weights too."
    ),
}
PUBLISHED_GLOBS = [
    "README.md",
    "portfolio/RESULTS.md",
    "portfolio/LEDGER.md",
    "portfolio/LEDGER-ENTRIES.md",
    "portfolio/projects/README.md",
    "portfolio/projects/*/index.md",
    "portfolio/essay/*.md",
    "docs/for-*.md",
    "docs/adr/*.md",
]
#: Pages merged into others: the old address keeps working.
REDIRECTS = {
    "docs/journey.html": "portfolio/LEDGER.html",
    "portfolio/index.html": "portfolio/projects/index.html",
    "portfolio/essay/index.html": "portfolio/projects/index.html",
    "portfolio/model-card.html": "portfolio/projects/index.html",
    "portfolio/essay/grokking-dense-attractor.html":
        "portfolio/essay/the-metric-that-called-a-circuit-dense.html",
    "portfolio/essay/zero-ablation-vs-mean-ablation.html":
        "portfolio/projects/rung-7-gpt2-small/index.html",
}
FRONT_MATTER_RE = re.compile(r"\A---\n.*?\n---\n", re.DOTALL)
# The same manifest tag syntax checked by scripts/docs_audit.py. The tags stay in
# the markdown sources (the record checks read them there) but are removed from
# the rendered site: Python-Markdown splits a paragraph around an HTML comment,
# which used to turn the README's manifest list into a column of stray commas.
MANIFEST_TAG_RE = re.compile(r"<!--\s*manifest:\s*\S+\s*-->")
TOC_WORD_THRESHOLD = 3000
ATTR_RE = re.compile(r'(href|src)="([^"]+)"')
TITLE_RE = re.compile(r"^#\s+(.+)$", re.MULTILINE)
RESULTS_TABLE_RE = re.compile(r"(<h2[^>]*>Three results</h2>.*?)<table>(.*?)</table>", re.DOTALL)
ROW_RE = re.compile(
    r"<tr>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*</tr>",
    re.DOTALL,
)
# Figure of each card on the home page, keyed by the rung label that opens the table row.
CARD_FIGURES = {
    "2 ": "exp2_grokking_curve.png",
    "7 ": "exp11_gpt2_l9h6.png",
}
#: Descriptive alt text for the home-page card figures.
CARD_ALT = {
    "2 ": (
        "Grokking curve on modular addition: validation accuracy jumps after "
        "training accuracy saturates"
    ),
    "7 ": "Effect of patching each GPT-2 name mover: direct path, later heads, whole network",
}
# Rungs with no figure of their own get an honest text panel instead of a
# borrowed or invented image. The panel carries the verdict, so the same
# claim is not repeated twice in the card.
CARD_STATUS = {
    "1b": ("Verdict", "No single circuit: 30 models, two families"),
}
PRIMARY_NAV = [
    ("Home", "index.html"),
    ("Results", "portfolio/RESULTS.html"),
    ("Ledger", "portfolio/LEDGER.html"),
    ("Paper", "paper.pdf"),
    ("Explorer", "explorer/index.html"),
    ("GitHub", REPO_URL),
]
READER_NAV = [
    ("For researchers", "docs/for-researchers.html"),
    ("For learners", "docs/for-learners.html"),
    ("Essays", "portfolio/essay/five-times-the-measurement-was-wrong.html"),
    ("Rungs", "portfolio/projects/index.html"),
    ("ADRs", "docs/adr/index.html"),
]

PAGE = Template(
    """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>$title</title>
$meta
<style>
:root { --bg:#fff; --fg:#1b1f24; --muted:#59636e; --line:#d1d9e0;
  --link:#0969da; --code:#f6f8fa; --card:#fff; --shadow:0 1px 2px rgba(27,31,36,.06); }
@media (prefers-color-scheme: dark) {
  :root { --bg:#0d1117; --fg:#e6edf3; --muted:#9198a1; --line:#30363d;
    --link:#4493f8; --code:#161b22; --card:#0d1117; --shadow:none; }
}
* { box-sizing:border-box; }
html { scroll-behavior:smooth; }
body { background:var(--bg); color:var(--fg);
  font:16px/1.65 system-ui,-apple-system,"Segoe UI",sans-serif; margin:0; }
a { color:var(--link); text-underline-offset:2px; }
a:hover { text-decoration-thickness:2px; }
:focus-visible { outline:2px solid var(--link); outline-offset:2px; border-radius:3px; }
.skip-link { position:absolute; left:-9999px; top:0; background:var(--bg); padding:8px 12px; }
.skip-link:focus { left:8px; z-index:10; }
.site-header { border-bottom:1px solid var(--line); padding:10px 16px; font-size:14px; }
.site-header nav { max-width:960px; margin:0 auto; display:flex; flex-wrap:wrap;
  align-items:baseline; gap:4px 16px; }
.site-header .nav-primary a { font-weight:500; }
.site-header .nav-secondary { margin-top:6px; color:var(--muted); }
.site-header .nav-secondary .nav-label { color:var(--muted); }
.site-header nav a { white-space:nowrap; text-decoration:none; }
.site-header nav a:hover { text-decoration:underline; }
.site-header nav a[aria-current="page"] { color:var(--fg); font-weight:700;
  text-decoration:underline; text-decoration-color:var(--link); text-decoration-thickness:2px; }
main { max-width:860px; margin:0 auto; padding:28px 16px 64px; }
h1, h2, h3 { line-height:1.25; scroll-margin-top:16px; }
h1 { margin:0 0 16px; font-size:2rem; }
h2 { margin-top:2.2rem; padding-bottom:.3rem; border-bottom:1px solid var(--line);
  font-size:1.45rem; }
h3 { margin-top:1.6rem; font-size:1.15rem; }
p, ul, ol, blockquote, table { margin:0 0 1rem; }
img { max-width:100%; height:auto; border-radius:6px; background:#fff; }
table { border-collapse:collapse; display:block; overflow-x:auto; max-width:100%; }
th, td { border:1px solid var(--line); padding:6px 12px; text-align:left; vertical-align:top; }
th { background:var(--code); }
code, pre { background:var(--code); border-radius:6px; }
code { padding:2px 5px; font-size:90%; }
pre { padding:12px 14px; overflow-x:auto; }
pre code { padding:0; }
ul.cards { list-style:none; padding:0; display:grid; gap:16px;
  grid-template-columns:repeat(auto-fill,minmax(260px,1fr)); }
ul.cards li { border:1px solid var(--line); border-radius:10px; padding:12px;
  background:var(--card); box-shadow:var(--shadow); }
ul.cards h3 { margin:8px 0; font-size:16px; }
ul.cards .verdict { font-weight:600; margin:6px 0; }
ul.cards img { width:100%; height:150px; object-fit:contain; background:#fff; border-radius:4px; }
ul.cards p { margin:8px 0; font-size:14px; }
.no-figure { height:150px; display:flex; flex-direction:column; justify-content:center;
  align-items:center; gap:6px; padding:10px; text-align:center; font-size:13px;
  color:var(--muted); background:var(--code); border:1px dashed var(--line);
  border-radius:4px; }
.no-figure .tag { font-size:11px; text-transform:uppercase; letter-spacing:.08em; }
blockquote { margin-left:0; padding:4px 16px; color:var(--muted);
  border-left:4px solid var(--line); }
blockquote p:last-child { margin-bottom:0; }
.toc { border:1px solid var(--line); border-radius:8px; background:var(--code);
  padding:12px 16px; margin:0 0 24px; font-size:14px; }
.toc .toc-title { font-weight:700; margin:0 0 6px; }
.toc ul { list-style:none; padding-left:0; margin:0; columns:2; column-gap:24px; }
.toc .toc-l3 { padding-left:1em; }
.toc a { text-decoration:none; }
.toc a:hover { text-decoration:underline; }
.site-footer { border-top:1px solid var(--line); color:var(--muted); font-size:13px;
  max-width:860px; margin:0 auto; padding:20px 16px 36px; }
.site-footer p { margin:.35rem 0; }
@media (max-width:640px) { .toc ul { columns:1; } h1 { font-size:1.65rem; } }
@media print {
  .site-header, .site-footer, .toc, .skip-link { display:none; }
  body { background:#fff; color:#000; }
  main { max-width:none; padding:0; }
  a { color:#000; }
}
</style></head><body>
<a class="skip-link" href="#content">Skip to content</a>
<header class="site-header">
<nav class="nav-primary" aria-label="Primary">$nav_primary</nav>
<nav class="nav-secondary" aria-label="For readers"><span class="nav-label">For readers:</span>
$nav_secondary</nav>
</header>
<main id="content">
$body
</main>
$footer
</body></html>
"""
)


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


def _esc(value: str) -> str:
    return html.escape(value, quote=True)


def repo_version(root: Path) -> str:
    """Version string from CITATION.cff, so the footer cannot drift from the release."""
    path = root / "CITATION.cff"
    if not path.exists():
        return ""
    match = re.search(
        r"(?m)^version:\s*['\"]?([^'\"\s]+)['\"]?\s*$", path.read_text(encoding="utf-8")
    )
    return match.group(1) if match else ""


def repo_doi(root: Path) -> str:
    """DOI from CITATION.cff once Zenodo has archived a release, else empty."""
    path = root / "CITATION.cff"
    if not path.exists():
        return ""
    match = re.search(
        r"(?m)^doi:\s*['\"]?([^'\"\s]+)['\"]?\s*$", path.read_text(encoding="utf-8")
    )
    return match.group(1) if match else ""


def _page_description(full_text: str, src: Path | None = None) -> str:
    """Use the curated description, front-matter description, or first prose paragraph.

    A plain character cut produced descriptions that stopped mid-sentence
    ("...path patching and…", "...published so that you…"). Prefer the last
    complete sentence that fits; only fall back to a word boundary with an
    ellipsis when no sentence ends in range, and never cut a word in half.
    """
    if src is not None:
        curated = DESCRIPTIONS.get(src.as_posix())
        if curated:
            return curated
    front = FRONT_MATTER_RE.match(full_text)
    if front:
        match = re.search(r"(?m)^description:\s*(.+)$", front.group(0))
        if match:
            desc = match.group(1).strip().strip("'\"")
            if desc:
                return desc
    text = FRONT_MATTER_RE.sub("", full_text)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    lines: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        while stripped.startswith(">"):
            stripped = stripped[1:].lstrip()
        if not lines:
            if (
                not stripped
                or stripped.startswith(("#", "<", "![", "|"))
                or MANIFEST_TAG_RE.fullmatch(stripped)
            ):
                continue
            lines.append(stripped)
        else:
            if not stripped or stripped.startswith(("#", "<", "|")):
                break
            if stripped.startswith(("- ", "* ")):
                break
            lines.append(stripped)
    raw = " ".join(lines)
    raw = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", raw)
    raw = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", raw)
    raw = re.sub(r"[`*_]", "", raw)
    raw = re.sub(r"\s+", " ", raw).strip()
    if len(raw) > 158:
        boundary = max(
            raw.rfind(". ", 0, 159),
            raw.rfind("! ", 0, 159),
            raw.rfind("? ", 0, 159),
        )
        if boundary >= 60:
            raw = raw[: boundary + 1]
        else:
            raw = raw[:155].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return raw


def _meta_tags(
    title: str,
    description: str,
    canonical: str,
    root_prefix: str,
    noindex: bool = False,
    jsonld: str = "",
) -> str:
    parts = [
        f'<meta name="description" content="{_esc(description)}">',
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="From Gradient to Transformer to Circuit">',
        f'<meta property="og:title" content="{_esc(title)}">',
        f'<meta property="og:description" content="{_esc(description)}">',
        f'<meta property="og:image" content="{_esc(OG_IMAGE_URL)}">',
        f'<meta property="og:image:alt" content="{_esc(OG_IMAGE_ALT)}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{_esc(title)}">',
        f'<meta name="twitter:description" content="{_esc(description)}">',
        f'<meta name="twitter:image" content="{_esc(OG_IMAGE_URL)}">',
        f'<meta name="twitter:image:alt" content="{_esc(OG_IMAGE_ALT)}">',
        f'<link rel="icon" href="{root_prefix}favicon.svg" type="image/svg+xml">',
    ]
    if canonical:
        parts.insert(1, f'<link rel="canonical" href="{_esc(canonical)}">')
        parts.insert(2, f'<meta property="og:url" content="{_esc(canonical)}">')
    if jsonld:
        parts.append(f'<script type="application/ld+json">{jsonld}</script>')
    if noindex:
        parts.append('<meta name="robots" content="noindex">')
    return "\n".join(parts)


def _jsonld(
    title: str,
    description: str,
    canonical: str,
    version: str,
    doi: str,
    is_home: bool,
) -> str:
    """Schema.org metadata, generated as JSON so the page cannot ship invalid JSON."""
    graph: list[dict[str, object]] = [
        {
            "@type": "WebPage",
            "name": title,
            "description": description,
            "url": canonical,
            "isPartOf": {
                "@type": "WebSite",
                "name": "From Gradient to Transformer to Circuit",
                "url": SITE_URL,
            },
        }
    ]
    if is_home:
        software: dict[str, object] = {
            "@type": "SoftwareSourceCode",
            "name": "From Gradient to Transformer to Circuit",
            "description": description,
            "codeRepository": REPO_URL,
            "license": f"{REPO_URL}/blob/main/LICENSE",
            "programmingLanguage": "Python",
            "version": version,
            "author": {
                "@type": "Person",
                "name": "Alessio Brillo",
                "url": GITHUB_PROFILE_URL,
            },
            "keywords": [
                "mechanistic interpretability",
                "transformers",
                "grokking",
                "superposition",
                "sparse autoencoders",
                "reproducible research",
            ],
        }
        if doi:
            software["identifier"] = f"https://doi.org/{doi}"
        graph.append(software)
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)


def _nav_links(items: list[tuple[str, str]], current: str, root_prefix: str) -> str:
    links: list[str] = []
    for label, target in items:
        if target.startswith(("http://", "https://")):
            links.append(f'<a href="{_esc(target)}">{_esc(label)}</a>')
            continue
        is_current = target == current
        if not is_current and target.endswith("/index.html"):
            # Section indexes mark their descendants current too (ADR pages -> ADRs,
            # rung pages -> Rungs); the root index is exact-match only.
            is_current = current.startswith(target[: -len("index.html")])
        attr = ' aria-current="page"' if is_current else ""
        links.append(f'<a href="{root_prefix}{_esc(target)}"{attr}>{_esc(label)}</a>')
    return " ".join(links)


def _footer_html(root_prefix: str, version: str, doi: str = "") -> str:
    ver = f" · v{_esc(version)}" if version else ""
    doi_link = (
        f' · <a href="https://doi.org/{_esc(doi)}">DOI</a>' if doi else ""
    )
    return (
        '<footer class="site-footer">\n'
        f"<p><strong>From Gradient to Transformer to Circuit</strong>{ver} · "
        f'<a href="{REPO_URL}/blob/main/LICENSE">MIT License</a>{doi_link}</p>\n'
        f'<p><a href="{REPO_URL}">Source on GitHub</a> · '
        f'<a href="{REPO_URL}/releases">Releases</a> · '
        f'<a href="{REPO_URL}/blob/main/CITATION.cff">Citation</a> · '
        f'<a href="{root_prefix}portfolio/projects/index.html">All pages</a></p>\n'
        f'<p>Written and maintained by '
        f'<a href="{GITHUB_PROFILE_URL}">Alessio Brillo</a> · '
        f'<a href="{DISCUSSIONS_URL}">Discussions</a> · '
        f'<a href="{ISSUES_URL}">Issues</a></p>\n'
        "</footer>"
    )


def _root_prefix_for(out_rel: str) -> str:
    parent = Path(out_rel).parent
    depth = 0 if parent == Path(".") else len(parent.parts)
    return "../" * depth


def render_page(
    body: str,
    *,
    title: str,
    description: str,
    out_rel: str,
    version: str,
    canonical: bool = True,
    noindex: bool = False,
    doi: str = "",
    is_home: bool = False,
) -> str:
    root_prefix = _root_prefix_for(out_rel)
    canonical_url = f"{SITE_URL}{out_rel}" if canonical else ""
    jsonld = (
        _jsonld(title, description, canonical_url, version, doi, is_home)
        if canonical_url
        else ""
    )
    return PAGE.substitute(
        title=_esc(title),
        meta=_meta_tags(
            title, description, canonical_url, root_prefix, noindex, jsonld=jsonld
        ),
        root=root_prefix,
        nav_primary=_nav_links(PRIMARY_NAV, out_rel, root_prefix),
        nav_secondary=_nav_links(READER_NAV, out_rel, root_prefix),
        footer=_footer_html(root_prefix, version, doi),
        body=body,
    )


def results_cards(body: str) -> str:
    """Turn the home page's results table into cards. The text is the README's, so the
    record has one source and `docs-audit` keeps checking it."""

    def cards(table: re.Match[str]) -> str:
        items = []
        for name, question, verdict, key_result in ROW_RE.findall(table.group(2)):
            label = re.sub(r"<[^>]+>", "", name)
            key = label[:2]
            figure = CARD_FIGURES.get(key)
            if figure:
                alt = CARD_ALT.get(key, label)
                panel = (
                    f'<img src="portfolio/figures/{figure}" alt="{_esc(alt)}" '
                    'loading="lazy" decoding="async">'
                )
                verdict_html = f'<p class="verdict">{verdict}</p>'
            elif key in CARD_STATUS:
                tag, claim = CARD_STATUS[key]
                panel = (
                    f'<div class="no-figure" role="note">'
                    f'<span class="tag">{_esc(tag)}</span>'
                    f"<span>{_esc(claim)}</span></div>"
                )
                verdict_html = ""
            else:
                panel = ""
                verdict_html = f'<p class="verdict">{verdict}</p>'
            items.append(
                f"<li>{panel}<h3>{name}</h3>{verdict_html}"
                f"<p><strong>{question}</strong></p><p>{key_result}</p></li>"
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


def _image_hints(body: str, *, eager_first: bool) -> str:
    """Lazy-load markdown images, keeping the README hero eager for LCP.

    Only markdown-rendered images (alt before src) are touched; raw HTML badges
    keep their attributes and load normally.
    """
    seen = 0

    def add(_match: re.Match[str]) -> str:
        nonlocal seen
        first = seen == 0
        seen += 1
        if eager_first and first:
            return '<img fetchpriority="high" decoding="async" '
        return '<img loading="lazy" decoding="async" '

    return re.sub(r'<img (?=alt=")', add, body)


def _render(
    src: Path, published: set[Path], root: Path, version: str, doi: str
) -> str:
    full_text = (root / src).read_text(encoding="utf-8")
    raw = FRONT_MATTER_RE.sub("", full_text)
    text = _strip_manifest_tags(raw)
    title_match = TITLE_RE.search(text)
    if title_match:
        title = title_match.group(1).strip()
    else:
        front = FRONT_MATTER_RE.match(full_text)
        fm_title = re.search(r"(?m)^title:\s*(.+)$", front.group(0)) if front else None
        title = fm_title.group(1).strip().strip("'\"") if fm_title else src.stem
    md = markdown.Markdown(
        extensions=["tables", "fenced_code", "sane_lists", "toc"],
        extension_configs={
            "toc": {"slugify": github_slugify, "permalink": False, "toc_depth": "2-3"}
        },
    )
    body = md.convert(text)
    if not re.search(r"<h1(?:\s|>)", body, re.IGNORECASE):
        # Front-matter-only pages (the rung project pages without an H1 and the
        # ADRs) need a visible page heading; GitHub renders the front matter,
        # the site strips it.
        heading_id = html.escape(github_slugify(title, "-"))
        body = f'<h1 id="{heading_id}">{html.escape(title)}</h1>\n' + body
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
    body = _image_hints(body, eager_first=src == Path("README.md"))
    if src == Path("README.md"):
        body = results_cards(body)
    return render_page(
        body,
        title=title,
        description=_page_description(full_text, src),
        out_rel=out_path(src).as_posix(),
        version=version,
        doi=doi,
        is_home=(src == Path("README.md")),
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


def _sitemap_xml(published: set[Path], root: Path) -> str:
    urls = {f"{SITE_URL}{out_path(src).as_posix()}" for src in published}
    for page in (root / "portfolio" / "explorer").glob("*.html"):
        urls.add(f"{SITE_URL}explorer/{page.name}")
    entries = "\n".join(f"  <url><loc>{html.escape(url)}</loc></url>" for url in sorted(urls))
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{entries}\n</urlset>\n"
    )


def _not_found_page(version: str) -> str:
    body = (
        "<h1>Page not found</h1>\n"
        "<p>The page you asked for is not here. Try the "
        '<a href="index.html">home page</a> or the '
        '<a href="portfolio/RESULTS.html">results</a>.</p>'
    )
    return render_page(
        body,
        title="Page not found — From Gradient to Transformer to Circuit",
        description="This page does not exist on the From Gradient to Transformer to Circuit site.",
        out_rel="404.html",
        version=version,
        canonical=False,
        noindex=True,
    )


def build_site(out: Path, root: Path = Path(".")) -> None:
    out.mkdir(parents=True, exist_ok=True)
    version = repo_version(root)
    doi = repo_doi(root)
    published = {
        p.relative_to(root) for pattern in PUBLISHED_GLOBS for p in sorted(root.glob(pattern))
    }
    for src in sorted(published):
        dest = out / out_path(src)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(_render(src, published, root, version, doi), encoding="utf-8")
    figures = root / "portfolio" / "figures"
    if figures.exists():
        shutil.copytree(figures, out / "portfolio" / "figures", dirs_exist_ok=True)
    favicon = figures / "favicon.svg"
    if favicon.exists():
        shutil.copy(favicon, out / "favicon.svg")
    explorer = root / "portfolio" / "explorer"
    if explorer.exists():
        shutil.copytree(explorer, out / "explorer", dirs_exist_ok=True)
        census = root / "results" / "circuit_census.json"
        if census.exists():  # census.html reads the run record itself
            shutil.copy(census, out / "explorer" / "census.json")
        for page in (out / "explorer").glob("*.html"):
            text = page.read_text(encoding="utf-8")
            page.write_text(text.replace("{{VERSION}}", _esc(version)), encoding="utf-8")
    pdf = root / "portfolio" / "paper" / "main.pdf"
    if pdf.exists():
        shutil.copy(pdf, out / "paper.pdf")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    (out / "sitemap.xml").write_text(_sitemap_xml(published, root), encoding="utf-8")
    (out / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}sitemap.xml\n", encoding="utf-8"
    )
    (out / "404.html").write_text(_not_found_page(version), encoding="utf-8")
    for old, new in REDIRECTS.items():
        if not (out / new).exists():  # a partial tree, as in the tests
            continue
        target = os.path.relpath(new, Path(old).parent).replace("\\", "/")
        (out / old).parent.mkdir(parents=True, exist_ok=True)
        (out / old).write_text(
            f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Moved</title>'
            f'<link rel="canonical" href="{SITE_URL}{new}">'
            f'<meta http-equiv="refresh" content="0; url={target}">'
            f'<p>This page moved to <a href="{target}">{target}</a>.</p></html>',
            encoding="utf-8",
        )
    problems = validate_site(out)
    if problems:
        raise ValueError("site validation failed:\n" + "\n".join(f"  - {p}" for p in problems))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("_site"))
    args = parser.parse_args()
    build_site(args.out)
    print(f"site written to {args.out}")


if __name__ == "__main__":
    main()

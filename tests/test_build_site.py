"""The Pages site used to be the raw `portfolio/` folder: markdown files and no
index.html, so the public URL returned 404 (found 2026-10-08)."""

from pathlib import Path

import pytest

from scripts.build_site import (
    CARD_ALT,
    CARD_FIGURES,
    CARD_STATUS,
    DESCRIPTIONS,
    GITHUB_PROFILE_URL,
    OG_IMAGE_URL,
    REDIRECTS,
    REPO_URL,
    SITE_URL,
    _footer_html,
    _jsonld,
    _page_description,
    build_site,
    github_slugify,
    out_path,
    repo_doi,
    rewrite_href,
    validate_site,
)


def _pages(site: Path) -> list[Path]:
    """The real pages: a redirect stub has no header, description or heading."""
    pages = sorted(site.rglob("*.html"))
    return [p for p in pages if 'http-equiv="refresh"' not in p.read_text(encoding="utf-8")]


def test_out_path_maps_markdown_to_html() -> None:
    assert out_path(Path("README.md")) == Path("index.html")
    assert out_path(Path("portfolio/README.md")) == Path("portfolio/index.html")
    assert out_path(Path("portfolio/RESULTS.md")) == Path("portfolio/RESULTS.html")
    assert out_path(Path("portfolio/projects/rung-1/index.md")) == Path(
        "portfolio/projects/rung-1/index.html"
    )


def test_published_links_become_relative_html() -> None:
    published = {Path("README.md"), Path("portfolio/RESULTS.md")}
    assert (
        rewrite_href("portfolio/RESULTS.md", Path("README.md"), published, Path("."))
        == "portfolio/RESULTS.html"
    )
    assert (
        rewrite_href(
            "../../RESULTS.md#rung-3", Path("portfolio/projects/x/index.md"), published, Path(".")
        )
        == "../../RESULTS.html#rung-3"
    )


def test_unpublished_repo_files_link_to_github(tmp_path: Path) -> None:
    (tmp_path / "07_capstone").mkdir()
    (tmp_path / "07_capstone" / "_MOC.md").write_text("x")
    href = rewrite_href("../07_capstone/_MOC.md", Path("portfolio/README.md"), set(), tmp_path)
    assert href == f"{REPO_URL}/blob/main/07_capstone/_MOC.md"


def test_external_and_anchor_links_are_untouched() -> None:
    for href in ("https://example.org/a.md", "#section", "mailto:a@b.c"):
        assert rewrite_href(href, Path("README.md"), set(), Path(".")) == href


@pytest.fixture(scope="module")
def site(tmp_path_factory: pytest.TempPathFactory) -> Path:
    out = tmp_path_factory.mktemp("site")
    build_site(out, Path("."))
    return out


def test_site_has_an_index_and_the_results_page(site: Path) -> None:
    assert (site / "index.html").stat().st_size > 1000
    assert (site / "portfolio" / "RESULTS.html").exists()
    assert (site / ".nojekyll").exists()


def test_site_ships_curated_figures_and_not_the_draft_launch_posts(site: Path) -> None:
    assert any((site / "portfolio" / "figures").glob("*.png"))
    for draft in ("threads", "space", "walkthrough"):
        assert not (site / "portfolio" / draft).exists()


def test_no_published_page_links_to_a_markdown_file(site: Path) -> None:
    import re

    for page in site.rglob("*.html"):
        hrefs = re.findall(r'href="([^"]+)"', page.read_text(encoding="utf-8"))
        local_md = [h for h in hrefs if not h.startswith(("http", "#", "mailto")) and ".md" in h]
        assert local_md == [], f"{page.relative_to(site)} links to {local_md[:3]}"


def test_home_page_shows_the_leading_results_as_cards(site: Path) -> None:
    import re

    page = (site / "index.html").read_text(encoding="utf-8")
    cards = re.search(r'<ul class="cards">(.*?)</ul>', page, re.DOTALL)
    assert cards is not None
    assert cards.group(1).count("<li>") == 3  # one per row of the README's results table
    images = re.findall(r'<img src="([^"]+)"[^>]*>', cards.group(1))
    assert len(images) == len(CARD_FIGURES)
    assert all((site / src).is_file() for src in images)
    assert 'class="verdict"' in cards.group(1)
    assert "of 56 frequencies" in cards.group(1)
    for alt in CARD_ALT.values():
        assert f'alt="{alt}"' in cards.group(1)
    assert 'loading="lazy" decoding="async"' in cards.group(1)
    assert "aria-label" not in cards.group(1)


def test_readme_results_table_is_the_compact_four_column_summary() -> None:
    text = Path("README.md").read_text(encoding="utf-8")
    assert "| Rung | Question | Verdict | Key result |" in text
    assert "| [2 Grokking]" in text
    assert "portfolio/RESULTS.md" in text


def test_home_hero_and_badges_keep_their_intended_image_hints(site: Path) -> None:
    import re

    home = (site / "index.html").read_text(encoding="utf-8")
    hero = re.search(r'<img[^>]*exp2_grokking_curve\.png[^>]*>', home)
    assert hero is not None and 'fetchpriority="high"' in hero.group(0)
    assert 'loading="lazy"' not in hero.group(0)
    badge = re.search(r'<img[^>]*img\.shields\.io[^>]*>', home)
    assert badge is not None and "loading=" not in badge.group(0)


def test_manifest_tags_do_not_split_paragraphs_on_the_site(site: Path) -> None:
    import re

    for page in site.rglob("*.html"):
        text = page.read_text(encoding="utf-8")
        assert "<!-- manifest" not in text, page.relative_to(site)
        assert not re.search(r"<p>\s*,\s*</p>", text), page.relative_to(site)
    home = (site / "index.html").read_text(encoding="utf-8")
    assert "manifest:" not in home


def test_cards_without_a_figure_use_a_text_status_panel(site: Path) -> None:
    import re

    page = (site / "index.html").read_text(encoding="utf-8")
    cards = re.search(r'<ul class="cards">(.*?)</ul>', page, re.DOTALL)
    assert cards is not None
    assert cards.group(1).count("no-figure") == len(CARD_STATUS)
    assert CARD_STATUS["1b"][1] in cards.group(1)
    assert 'class="no-figure" role="note"><span class="tag">' in cards.group(1)
    assert "aria-label" not in cards.group(1)


def test_site_ships_meta_favicon_sitemap_robots_and_404(site: Path) -> None:
    home = (site / "index.html").read_text(encoding="utf-8")
    assert f'<link rel="canonical" href="{SITE_URL}index.html">' in home
    assert f'<meta property="og:image" content="{OG_IMAGE_URL}">' in home
    assert '<meta property="og:image:alt" content="From Gradient to Transformer to Circuit' in home
    assert '<meta name="twitter:card" content="summary_large_image">' in home
    assert '<meta name="twitter:image:alt" content="From Gradient to Transformer to Circuit' in home
    assert '<meta name="description" content="I train small transformers from scratch' in home
    assert (site / "favicon.svg").is_file()
    assert (site / "portfolio" / "figures" / "og_card.png").is_file()
    robots = (site / "robots.txt").read_text(encoding="utf-8")
    assert f"Sitemap: {SITE_URL}sitemap.xml" in robots
    sitemap = (site / "sitemap.xml").read_text(encoding="utf-8")
    for rel in (
        "index.html",
        "portfolio/RESULTS.html",
        "docs/adr/index.html",
        "docs/adr/index.html",
        "docs/adr/0040-gpt2-attribution-patching.html",
        "portfolio/projects/index.html",
        "explorer/index.html",
        "explorer/grokking.html",
        "explorer/census.html",
    ):
        assert f"<loc>{SITE_URL}{rel}</loc>" in sitemap, rel
    not_found = (site / "404.html").read_text(encoding="utf-8")
    assert "Page not found" in not_found
    assert '<meta name="robots" content="noindex">' in not_found
    assert 'rel="canonical"' not in not_found
    results = (site / "portfolio" / "RESULTS.html").read_text(encoding="utf-8")
    assert 'content="&gt;' not in results
    assert '<meta name="description" content="Thesis:' in results


def test_meta_descriptions_are_curated_and_complete_sentences(site: Path) -> None:
    import html
    import re

    for src, expected in DESCRIPTIONS.items():
        out = out_path(Path(src)).as_posix()
        page = (site / out).read_text(encoding="utf-8")
        match = re.search(r'<meta name="description" content="([^"]+)"', page)
        assert match is not None, src
        assert html.unescape(match.group(1)) == expected, src
        assert not expected.endswith((" and", " the", " so that you", "…", ":")), src


def test_home_page_has_schema_jsonld_with_version_and_author(site: Path) -> None:
    import json
    import re

    home = (site / "index.html").read_text(encoding="utf-8")
    match = re.search(
        r'<script type="application/ld\+json">(.*?)</script>', home, re.DOTALL
    )
    assert match is not None
    data = json.loads(match.group(1))
    assert data["@context"] == "https://schema.org"
    types = {node["@type"]: node for node in data["@graph"]}
    assert "WebPage" in types and "SoftwareSourceCode" in types
    software = types["SoftwareSourceCode"]
    assert software["author"]["url"] == "https://github.com/AlessioBrillo"
    assert software["version"] == "4.1.0"
    assert software["codeRepository"] == REPO_URL
    assert "identifier" not in software  # no DOI until Zenodo mints one
    adr = (site / "docs/adr/0040-gpt2-attribution-patching.html").read_text(
        encoding="utf-8"
    )
    adr_data = json.loads(
        re.search(r'<script type="application/ld\+json">(.*?)</script>', adr, re.DOTALL)
        .group(1)
    )
    assert [node["@type"] for node in adr_data["@graph"]] == ["WebPage"]
    assert _jsonld("T", "D", "https://example.org/", "3.5.0", "10.5281/x", True).count(
        "https://doi.org/10.5281/x"
    ) == 1


def test_adr_and_rung_index_pages_are_published(site: Path) -> None:
    adr = (site / "docs" / "adr" / "index.html").read_text(encoding="utf-8")
    assert "Architecture decision records" in adr
    assert "Index of the architecture decisions" in adr
    adr_page = (site / "docs" / "adr" / "0040-gpt2-attribution-patching.html").read_text(
        encoding="utf-8"
    )
    assert "<title>Rung 6, attribution patching on GPT-2 small" in adr_page
    assert "Pre-registers attribution patching against exact activation patching" in adr_page
    rungs = (site / "portfolio" / "projects" / "index.html").read_text(encoding="utf-8")
    assert "Rung index" in rungs
    assert "rung-2-grokking/index.html" in rungs


def test_every_generated_page_has_one_visible_h1_and_a_real_title(site: Path) -> None:
    import re

    for page in _pages(site):
        text = page.read_text(encoding="utf-8")
        rel = page.relative_to(site).as_posix()
        assert len(re.findall(r"<h1(?:\s[^>]*)?>.*?</h1>", text, re.DOTALL)) == 1, rel
        title = re.search(r"<title>([^<]+)</title>", text)
        assert title is not None and title.group(1) != "index", rel


def test_meta_descriptions_all_avoid_mid_paragraph_cuts(site: Path) -> None:
    import html
    import re

    for page in _pages(site):
        text = page.read_text(encoding="utf-8")
        match = re.search(r'<meta name="description" content="([^"]+)"', text)
        assert match is not None, page
        description = html.unescape(match.group(1))
        assert description.strip() == description and 40 <= len(description) <= 160, (
            page,
            len(description),
            description,
        )
        assert "…" not in description, (page, description)
        assert not description.endswith((" and", " the", " so that you", ":", "&quot;")), (
            page,
            description,
        )


def test_page_description_prefers_a_complete_sentence_over_a_midword_cut() -> None:
    first = "A first sentence that stays whole because it ends before the limit."
    text = first + " " + "More words that would have been cut mid sentence " * 5
    description = _page_description(text)
    assert description == first
    assert not description.endswith("…")


def test_page_description_falls_back_to_a_word_boundary_never_mid_word() -> None:
    text = "A" * 60 + " " + "B" * 60 + " " + "C" * 80
    description = _page_description(text)
    assert description == "A" * 60 + " " + "B" * 60 + "…"


def test_repo_doi_reads_citation_cff_and_footer_links_it(tmp_path: Path) -> None:
    assert repo_doi(tmp_path) == ""
    (tmp_path / "CITATION.cff").write_text(
        "version: 3.8.0\ndoi: 10.5281/zenodo.1234567\n", encoding="utf-8"
    )
    assert repo_doi(tmp_path) == "10.5281/zenodo.1234567"
    footer = _footer_html("", "3.8.0", "10.5281/zenodo.1234567")
    assert 'href="https://doi.org/10.5281/zenodo.1234567">DOI</a>' in footer


def test_ledger_index_links_match_its_audit_headings() -> None:
    import re

    text = Path("portfolio/LEDGER.md").read_text(encoding="utf-8")
    entries = Path("portfolio/LEDGER-ENTRIES.md").read_text(encoding="utf-8")
    headings = [h for h in re.findall(r"^## (.+)$", entries, flags=re.M) if re.match(r"\d{4}-", h)]
    links = re.findall(
        r"^\| \d{4}-\d{2}-\d{2} \| \[[^\]]+\]\(LEDGER-ENTRIES\.md#([^)]+)\) \|$", text, flags=re.M
    )
    assert links == [github_slugify(h, "-") for h in headings]


def test_every_page_has_nav_skip_link_footer_and_current_page_marker(site: Path) -> None:
    import re

    for page in _pages(site):
        text = page.read_text(encoding="utf-8")
        rel = page.relative_to(site).as_posix()
        assert 'class="skip-link" href="#content"' in text, rel
        assert 'id="content"' in text, rel
        assert 'aria-label="Primary"' in text, rel
        assert 'aria-label="For readers"' in text, rel
        assert "v4.1.0" in text and "MIT License" in text, rel
        assert "Written and maintained by" in text, rel
        assert f'href="{GITHUB_PROFILE_URL}">Alessio Brillo</a>' in text, rel
        assert "{{VERSION}}" not in text, rel
        if rel not in ("404.html", "explorer/index.html", "explorer/grokking.html",
                       "explorer/census.html"):
            assert 'aria-current="page"' in text, rel
    for rel, label in (
        ("index.html", "Home"),
        ("portfolio/RESULTS.html", "Results"),
        ("portfolio/LEDGER.html", "Ledger"),
        ("docs/for-researchers.html", "For researchers"),
        ("docs/for-learners.html", "For learners"),
        ("portfolio/projects/index.html", "Rungs"),
        ("portfolio/projects/rung-2-grokking/index.html", "Rungs"),
        ("docs/adr/index.html", "ADRs"),
        ("docs/adr/0040-gpt2-attribution-patching.html", "ADRs"),
    ):
        text = (site / rel).read_text(encoding="utf-8")
        assert re.search(rf'<a href="[^"]*" aria-current="page">{label}</a>', text), rel
    explorer = (site / "explorer" / "index.html").read_text(encoding="utf-8")
    assert 'href="../explorer/index.html" aria-current="page"' in explorer
    assert 'rel="canonical"' in explorer and 'property="og:image"' in explorer
    assert 'href="../favicon.svg"' in explorer


def test_long_pages_have_a_toc_and_github_compatible_heading_ids(site: Path) -> None:
    ledger = (site / "portfolio" / "LEDGER-ENTRIES.html").read_text(encoding="utf-8")
    assert 'class="toc"' in ledger
    results = (site / "portfolio" / "RESULTS.html").read_text(encoding="utf-8")
    assert 'id="summary"' in results
    assert github_slugify("Rung 7 — The Instrumentation (ADR-0034; ok)", "-") == (
        "rung-7--the-instrumentation-adr-0034-ok"
    )


def test_every_local_link_and_anchor_in_the_site_resolves(site: Path) -> None:
    assert validate_site(site) == []


def test_validate_site_reports_a_broken_link_and_a_missing_anchor(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text(
        '<a href="missing.html">x</a><a href="#nope">y</a>'
        '<a href="other.html#ok">z</a><img src="missing.png">',
        encoding="utf-8",
    )
    (tmp_path / "other.html").write_text('<h2 id="ok">ok</h2>', encoding="utf-8")
    problems = validate_site(tmp_path)
    assert len(problems) == 3
    assert any("broken href missing.html" in p for p in problems)
    assert any("missing anchor #nope" in p for p in problems)
    assert any("broken src missing.png" in p for p in problems)


def test_the_address_of_a_merged_page_leads_to_its_new_page(site: Path) -> None:
    for old, new in REDIRECTS.items():
        text = (site / old).read_text(encoding="utf-8")
        target = text.split("url=", 1)[1].split('"', 1)[0]
        assert ((site / old).parent / target).resolve() == (site / new).resolve()
        assert (site / new).is_file()


def test_the_census_page_reads_the_record_and_its_labels_in_order(site: Path) -> None:
    import json

    from src.experiments.exp14_circuit_census import LABELS

    page = (site / "explorer" / "census.html").read_text(encoding="utf-8")
    listed = json.loads(page.split("const LABELS = ", 1)[1].split(";", 1)[0])
    assert ["empty", *listed[1:]] == LABELS[: len(listed)]
    record = json.loads((site / "explorer" / "census.json").read_text(encoding="utf-8"))
    for row in record["per_seed_metrics"]:
        assert all(f"keep_{name}" in row for name in listed)
        assert row["label_index"] < len(listed)
    for seed in (100, 105, 108, 128):  # the buttons of the page
        assert seed in record["seeds"] and f'data-seed="{seed}"' in page

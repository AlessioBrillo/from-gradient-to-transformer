"""The Pages site used to be the raw `portfolio/` folder: markdown files and no
index.html, so the public URL returned 404 (found 2026-10-08)."""

from pathlib import Path

import pytest

from scripts.build_site import (
    CARD_FIGURES,
    CARD_STATUS,
    OG_IMAGE_URL,
    REPO_URL,
    SITE_URL,
    build_site,
    github_slugify,
    out_path,
    rewrite_href,
    validate_site,
)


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


def test_home_page_shows_every_rung_as_a_card_with_its_figure(site: Path) -> None:
    import re

    page = (site / "index.html").read_text(encoding="utf-8")
    cards = re.search(r'<ul class="cards">(.*?)</ul>', page, re.DOTALL)
    assert cards is not None
    assert cards.group(1).count("<li>") == 9  # one per row of the README's results table
    images = re.findall(r'<img src="([^"]+)"', cards.group(1))
    assert len(images) == len(CARD_FIGURES)
    assert all((site / src).is_file() for src in images)


def test_manifest_tags_do_not_split_paragraphs_on_the_site(site: Path) -> None:
    import re

    for page in site.rglob("*.html"):
        text = page.read_text(encoding="utf-8")
        assert "<!-- manifest" not in text, page.relative_to(site)
        assert not re.search(r"<p>\s*,\s*</p>", text), page.relative_to(site)
    home = (site / "index.html").read_text(encoding="utf-8")
    assert "The manifests behind that table: Rung 1c, Rung 1, Rung 2" in home


def test_cards_without_a_figure_use_a_text_status_panel(site: Path) -> None:
    import re

    page = (site / "index.html").read_text(encoding="utf-8")
    cards = re.search(r'<ul class="cards">(.*?)</ul>', page, re.DOTALL)
    assert cards is not None
    assert cards.group(1).count("no-figure") == len(CARD_STATUS)
    assert "Both pre-registered verdicts NEGATIVE" in cards.group(1)
    assert "ablation stages did not reproduce" in cards.group(1)


def test_site_ships_a_readable_accessible_roadmap_svg(site: Path) -> None:
    import xml.etree.ElementTree as ET

    svg_path = site / "portfolio" / "figures" / "roadmap.svg"
    assert svg_path.is_file()
    home = (site / "index.html").read_text(encoding="utf-8")
    assert 'src="portfolio/figures/roadmap.svg"' in home
    root = ET.parse(svg_path).getroot()
    ns = "{http://www.w3.org/2000/svg}"
    assert root.find(f"{ns}title") is not None
    assert root.find(f"{ns}desc") is not None
    assert root.attrib.get("role") == "img"
    backgrounds = [
        rect.attrib.get("fill")
        for rect in root.findall(f"{ns}rect")
        if rect.attrib.get("width") == "1148"
    ]
    assert backgrounds == ["#ffffff"], "roadmap needs an explicit light card background"
    text = svg_path.read_text(encoding="utf-8")
    assert "v3.5.0" in text
    assert "#1b1f24" in text and "#57606a" in text


def test_site_ships_meta_favicon_sitemap_robots_and_404(site: Path) -> None:
    home = (site / "index.html").read_text(encoding="utf-8")
    assert f'<link rel="canonical" href="{SITE_URL}index.html">' in home
    assert f'<meta property="og:image" content="{OG_IMAGE_URL}">' in home
    assert '<meta name="twitter:card" content="summary_large_image">' in home
    assert '<meta name="description" content="I train small transformers from scratch' in home
    assert (site / "favicon.svg").is_file()
    assert (site / "portfolio" / "figures" / "og_card.png").is_file()
    robots = (site / "robots.txt").read_text(encoding="utf-8")
    assert f"Sitemap: {SITE_URL}sitemap.xml" in robots
    sitemap = (site / "sitemap.xml").read_text(encoding="utf-8")
    for rel in (
        "index.html",
        "portfolio/RESULTS.html",
        "docs/journey.html",
        "docs/audit-kit.html",
        "explorer/index.html",
    ):
        assert f"<loc>{SITE_URL}{rel}</loc>" in sitemap, rel
    not_found = (site / "404.html").read_text(encoding="utf-8")
    assert "Page not found" in not_found
    assert '<meta name="robots" content="noindex">' in not_found
    assert 'rel="canonical"' not in not_found
    results = (site / "portfolio" / "RESULTS.html").read_text(encoding="utf-8")
    assert 'content="&gt;' not in results
    assert '<meta name="description" content="Thesis:' in results


def test_every_page_has_nav_skip_link_footer_and_current_page_marker(site: Path) -> None:
    import re

    for page in sorted(site.rglob("*.html")):
        text = page.read_text(encoding="utf-8")
        rel = page.relative_to(site).as_posix()
        assert 'class="skip-link" href="#content"' in text, rel
        assert 'id="content"' in text, rel
        assert 'aria-label="Primary"' in text, rel
        assert 'aria-label="For readers"' in text, rel
        assert "v3.5.0" in text and "MIT License" in text, rel
        assert "{{VERSION}}" not in text, rel
        if rel not in ("404.html", "explorer/index.html"):
            assert 'aria-current="page"' in text, rel
    for rel, label in (
        ("index.html", "Home"),
        ("portfolio/RESULTS.html", "Results"),
        ("portfolio/LEDGER.html", "Ledger"),
        ("docs/for-hiring.html", "For hiring"),
        ("docs/for-researchers.html", "For researchers"),
        ("docs/for-learners.html", "For learners"),
        ("docs/journey.html", "Journey"),
        ("docs/audit-kit.html", "Audit kit"),
        ("portfolio/model-card.html", "Model card"),
    ):
        text = (site / rel).read_text(encoding="utf-8")
        assert re.search(rf'<a href="[^"]*" aria-current="page">{label}</a>', text), rel
    explorer = (site / "explorer" / "index.html").read_text(encoding="utf-8")
    assert 'href="../explorer/index.html" aria-current="page"' in explorer
    assert 'rel="canonical"' in explorer and 'property="og:image"' in explorer
    assert 'href="../favicon.svg"' in explorer


def test_long_pages_have_a_toc_and_github_compatible_heading_ids(site: Path) -> None:
    for name in ("portfolio/RESULTS.html", "portfolio/LEDGER.html"):
        text = (site / name).read_text(encoding="utf-8")
        assert 'class="toc"' in text, name
    results = (site / "portfolio" / "RESULTS.html").read_text(encoding="utf-8")
    assert 'id="honesty-ledger"' in results
    assert (
        'id="rung-7--the-instrumentation-on-gpt-2-small-pre-registered-adr-0034-'
        'instrument-validated-causal-stages-not-reproduced"' in results
    )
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

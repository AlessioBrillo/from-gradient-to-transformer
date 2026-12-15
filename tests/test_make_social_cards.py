"""The Open Graph card and GitHub social preview must keep their exact pixel sizes."""

from pathlib import Path

import matplotlib.image as mpimg

from scripts.make_social_cards import render_card


def test_render_card_writes_exact_pixel_dimensions(tmp_path: Path) -> None:
    out = tmp_path / "card.png"
    render_card(out, 320, 168)
    assert out.is_file()
    image = mpimg.imread(out)
    assert image.shape[0] == 168
    assert image.shape[1] == 320


def test_committed_social_cards_have_expected_dimensions() -> None:
    og = mpimg.imread("portfolio/figures/og_card.png")
    assert og.shape[:2] == (630, 1200)
    social = mpimg.imread(".github/social-preview.png")
    assert social.shape[:2] == (640, 1280)

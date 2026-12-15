#!/usr/bin/env python3
"""Render the Open Graph card and the GitHub social preview.

Both are generated from the same typographic design with matplotlib (a declared
dependency) so re-running this script reproduces the committed images. The
Open Graph card is 1200x630 and ships with the site; the social preview is
1280x640 and is uploaded manually in the repository settings.

Usage: uv run python scripts/make_social_cards.py
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

BG = "#0d1117"
PANEL = "#161b22"
LINE = "#30363d"
FG = "#e6edf3"
MUTED = "#9198a1"
ACCENT = "#4493f8"
GOLD = "#ffd33d"


def render_card(path: Path, width: int = 1200, height: int = 630) -> None:
    """Write one social card at exactly width x height pixels."""
    dpi = 100
    scale = width / 1200
    fig = plt.figure(figsize=(width / dpi, height / dpi), dpi=dpi, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.add_patch(plt.Rectangle((0, 0), 0.012, 1, color=ACCENT, clip_on=False))
    ax.text(
        0.065,
        0.865,
        "MECHANISTIC INTERPRETABILITY",
        color=ACCENT,
        fontsize=13 * scale,
        fontweight="bold",
        va="center",
        transform=ax.transAxes,
    )
    ax.text(
        0.065,
        0.78,
        "From Gradient\nto Transformer\nto Circuit",
        color=FG,
        fontsize=42 * scale,
        fontweight="bold",
        va="top",
        linespacing=1.16,
        transform=ax.transAxes,
    )
    ax.text(
        0.065,
        0.31,
        "Training small transformers from scratch and\nreverse-engineering what they learn.",
        color=MUTED,
        fontsize=16 * scale,
        va="top",
        linespacing=1.4,
        transform=ax.transAxes,
    )
    ax.text(
        0.065,
        0.085,
        "Alessio Brillo  ·  github.com/AlessioBrillo/from-gradient-to-transformer",
        color=MUTED,
        fontsize=11 * scale,
        va="center",
        transform=ax.transAxes,
    )

    # A small abstract curve panel: decorative, not a data figure.
    panel = FancyBboxPatch(
        (0.64, 0.22),
        0.30,
        0.56,
        boxstyle="round,pad=0.012,rounding_size=0.02",
        facecolor=PANEL,
        edgecolor=LINE,
        linewidth=1.2,
    )
    ax.add_patch(panel)
    x = np.linspace(0.665, 0.915, 120)
    t = (x - 0.665) / 0.25
    y = 0.34 + 0.32 / (1.0 + np.exp(-(t - 0.56) * 14))
    ax.plot(x, y, color=ACCENT, linewidth=3 * scale, solid_capstyle="round")
    ax.scatter([0.915], [y[-1]], color=GOLD, s=55 * scale, zorder=5)
    ax.text(
        0.665,
        0.285,
        "every claim traced to a manifest",
        color=MUTED,
        fontsize=9.5 * scale,
        va="center",
        transform=ax.transAxes,
    )

    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi, facecolor=BG)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()
    render_card(args.root / "portfolio" / "figures" / "og_card.png", 1200, 630)
    render_card(args.root / ".github" / "social-preview.png", 1280, 640)
    print("wrote portfolio/figures/og_card.png and .github/social-preview.png")


if __name__ == "__main__":
    main()

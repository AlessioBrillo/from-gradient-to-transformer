"""Plot the Rung 6 runs: the ADR-0040 scatter and the ADR-0042 path effects.

Reads only the tracked manifests `results/gpt2_atp_heads.json` and
`results/gpt2_l9h6_paths.json`, so every plotted value traces to them.

    python scripts/plot_gpt2_atp.py
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
N_LAYERS = N_HEADS = 12
NAME_MOVERS = ((9, 6), (9, 9), (10, 0))


def main() -> None:
    manifest = json.loads((ROOT / "results/gpt2_atp_heads.json").read_text(encoding="utf-8"))
    agg = manifest["aggregate"]
    heads = [(lay, head) for lay in range(N_LAYERS) for head in range(N_HEADS)]
    exact = {h: agg[f"patch_{h[0]}_{h[1]}"]["mean"] for h in heads}
    estimate = {h: agg[f"atp_{h[0]}_{h[1]}"]["mean"] for h in heads}
    lo = min(*exact.values(), *estimate.values())
    hi = max(*exact.values(), *estimate.values())
    pad = 0.05 * (hi - lo)

    fig, ax = plt.subplots(figsize=(5, 4.6), constrained_layout=True)
    ax.plot([lo - pad, hi + pad], [lo - pad, hi + pad], color="#c3c2b7", lw=1, zorder=1)
    for group, color, label in (
        ([h for h in heads if h not in NAME_MOVERS], "#2a78d6", "other heads"),
        (list(NAME_MOVERS), "#eb6834", "name movers"),
    ):
        ax.scatter(
            [exact[h] for h in group],
            [estimate[h] for h in group],
            s=36,
            color=color,
            edgecolors="white",
            linewidths=0.8,
            label=label,
            zorder=2,
        )
    for lay, head in NAME_MOVERS:
        ax.annotate(
            f"L{lay}H{head}",
            (exact[lay, head], estimate[lay, head]),
            textcoords="offset points",
            xytext=(7, -3),
            fontsize=8,
            color="#0b0b0b",
        )
    ax.set_xlim(lo - pad, hi + pad)
    ax.set_ylim(lo - pad, hi + pad)
    ax.set_xlabel("exact patching: change of the logit difference")
    ax.set_ylabel("attribution estimate of the same change")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8)
    rho = agg["spearman"]["mean"]
    ax.set_title(f"GPT-2 small, 144 heads, three seeds (Spearman {rho:.3f})", fontsize=9)
    out = ROOT / "portfolio" / "figures" / "exp10_gpt2_atp.png"
    fig.savefig(out, dpi=150)
    print(f"wrote {out}")


def plot_paths() -> None:
    """ADR-0042: each sender's effect by its direct path, through the named receivers, in total."""
    manifest = json.loads((ROOT / "results/gpt2_l9h6_paths.json").read_text(encoding="utf-8"))
    agg = manifest["aggregate"]
    senders = ("L9H6", "L9H9", "L10H0")
    series = (
        ("direct", "direct path", "#2a78d6"),
        ("indirect_named", "through negative and backup name movers", "#eb6834"),
        ("total", "whole network", "#1baf7a"),
    )
    fig, ax = plt.subplots(figsize=(6.4, 4.2), constrained_layout=True)
    width = 0.26
    for i, (key, label, color) in enumerate(series):
        bars = ax.bar(
            [x + (i - 1) * (width + 0.02) for x in range(len(senders))],
            [agg[f"{s}_{key}"]["mean"] for s in senders],
            width,
            color=color,
            label=label,
        )
        ax.bar_label(bars, fmt="%+.2f", fontsize=8, padding=2, color="#0b0b0b")
    ax.axhline(0, color="#c3c2b7", lw=1)
    ax.margins(y=0.12)
    ax.set_xticks(range(len(senders)), senders)
    ax.set_ylabel("change of the logit difference")
    ax.spines[["top", "right", "bottom"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8)
    ax.set_title("GPT-2 small, patching one head from the corrupted run (3 seeds)", fontsize=9)
    out = ROOT / "portfolio" / "figures" / "exp11_gpt2_l9h6.png"
    fig.savefig(out, dpi=150)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
    plot_paths()

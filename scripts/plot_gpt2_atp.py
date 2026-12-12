"""Plot the ADR-0040 run: the attribution estimate against exact patching, one point per head.

Reads only the tracked manifest `results/gpt2_atp_heads.json`, so every plotted value traces
to it.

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


if __name__ == "__main__":
    main()

"""Plot ADR-0056 (family by initial weights and data) and ADR-0057 (drift with and without decay).

Reads only the tracked records.

    python scripts/plot_circuit_origin.py
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    record = json.loads((ROOT / "results/circuit_origin.json").read_text(encoding="utf-8"))
    cells = {(int(r["init_seed"]), int(r["data_seed"])): r["keep_QK_at_250"]
             for r in record["per_seed_metrics"]}
    inits, streams = sorted({i for i, _ in cells}), sorted({s for _, s in cells})
    grid = np.array([[cells[i, s] for s in streams] for i in inits])
    order = np.argsort((grid >= 0.5).sum(axis=1), kind="stable")
    fig, (ax, right) = plt.subplots(
        1, 2, figsize=(10.4, 5.2), width_ratios=[1.7, 1], constrained_layout=True)
    image = ax.imshow(grid[order], cmap="Blues", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(streams)), [
        f"{s}\n{n}/{len(inits)}" for s, n in zip(streams, (grid >= 0.5).sum(axis=0))])
    ax.set_yticks(range(len(inits)), [
        f"{inits[i]}  {(grid[i] >= 0.5).sum()}/{len(streams)}" for i in order])
    ax.set_xticks(np.arange(len(streams) - 1) + 0.5, minor=True)
    ax.set_yticks(np.arange(len(inits) - 1) + 0.5, minor=True)
    ax.grid(which="minor", color="white", lw=2)
    ax.tick_params(which="both", length=0)
    ax.set_xlabel("training data (seed, and how many models do without the value)")
    ax.set_ylabel("initial weights (seed, and how many models do without the value)")
    fig.colorbar(image, ax=ax, label="copy accuracy without the value, epoch 250")
    for side in ax.spines.values():
        side.set_visible(False)
    ax.set_title("What decides the family (ADR-0056)", fontsize=10)
    pairs = json.loads((ROOT / "results/circuit_drift.json").read_text(encoding="utf-8"))
    for same, colour, style, name in ((1.0, "#59636e", "-", "same family at epoch 250"),
                                      (0.0, "#b03a00", "--", "another family at epoch 250")):
        rows = [r for r in pairs["per_seed_metrics"] if r["same_family_early"] == same]
        falls = np.array([[r["decay_fall"], r["none_fall"]] for r in rows]).T
        lines = right.plot([0, 1], falls, style, color=colour, marker="o", ms=4, lw=1.2, alpha=0.75)
        lines[0].set_label(f"{name} ({len(rows)} pairs)")
    right.axhline(0.2, color="black", lw=1, ls=":", label="above: it drifts")
    right.set_ylim(-0.05, 1.0)
    right.set_xticks([0, 1], ["weight decay 0.1", "no weight decay"])
    right.set_xlim(-0.2, 1.2)
    right.set_ylabel("fall of the accuracy without the query, epoch 250 to 3000")
    right.set_title("What makes it drift (ADR-0057)", fontsize=10)
    right.legend(fontsize=8, frameon=False, loc="upper right")
    for side in ("top", "right"):
        right.spines[side].set_visible(False)
    out = ROOT / "portfolio" / "figures" / "exp16_circuit_origin.png"
    fig.savefig(out, dpi=150)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()

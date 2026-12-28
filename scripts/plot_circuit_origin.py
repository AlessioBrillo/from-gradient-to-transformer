"""Plot the ADR-0056 grid: which family each pair of initial weights and training data ends in.

Reads only the tracked record.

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
    fig, ax = plt.subplots(figsize=(6.4, 5.2), constrained_layout=True)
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
    out = ROOT / "portfolio" / "figures" / "exp16_circuit_origin.png"
    fig.savefig(out, dpi=150)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()

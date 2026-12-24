"""Plot the ADR-0052 census: what is enough for each model to copy, and its label while training.

Reads only the tracked record.

    python scripts/plot_circuit_census.py
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
LABELS = ["none", "Q", "K", "V", "QK", "QV", "KV", "QKV"]  # by index in the record
ORDER = ["KV", "QKV", "QV", "QK", "K", "Q"]
EPOCHS = ("250", "500", "1000", "2000")


def main() -> None:
    record = json.loads((ROOT / "results/circuit_census.json").read_text(encoding="utf-8"))
    rows = sorted(record["per_seed_metrics"], key=lambda r: (
        r["keep_QK"] > 0.5, ORDER.index(LABELS[int(r["label_index"])]), -r["keep_KV"]))
    accuracy = np.array([[r[f"keep_{s}"] for s in LABELS] for r in rows])
    fig, (a, b) = plt.subplots(
        1, 2, figsize=(8.4, 6.4), sharey=True, width_ratios=[1.25, 1], constrained_layout=True)
    image = a.imshow(accuracy, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    a.set_xticks(range(len(LABELS)), LABELS)
    a.set_yticks([])
    a.set_ylabel("30 models, one per row")
    a.set_xlabel("layer 1 reaches layer 2 only through")
    a.set_title("Copy accuracy", fontsize=10)
    split = sum(r["keep_QK"] <= 0.5 for r in rows) - 0.5
    for ax in (a, b):
        ax.axhline(split, color="black", lw=1)
    fig.colorbar(image, ax=a, location="left", shrink=0.5)
    for y, r in enumerate(rows):
        names = [LABELS[int(r[f"label_index_at_{e}"])] for e in EPOCHS]
        names.append(LABELS[int(r["label_index"])])
        changed = names[0] != names[-1]
        for x, name in enumerate(names):
            b.text(x, y, name, ha="center", va="center", fontsize=8,
                   color="#b03a00" if changed else "#59636e",
                   fontweight="bold" if changed else "normal")
    b.set_xlim(-0.5, len(EPOCHS) + 0.5)
    b.set_xticks(range(len(EPOCHS) + 1), [*EPOCHS, "3000"])
    b.set_xlabel("epoch")
    b.set_title("Smallest set that is enough (bold: it changed)", fontsize=10)
    for side in ("top", "right", "left", "bottom"):
        b.spines[side].set_visible(False)
    out = ROOT / "portfolio" / "figures" / "exp14_circuit_census.png"
    fig.savefig(out, dpi=150)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()

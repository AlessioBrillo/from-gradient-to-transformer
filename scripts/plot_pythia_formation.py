"""Plot the ADR-0037 run: the three measures against Pythia-70m training step.

Reads only the tracked manifest, so every plotted value traces to it.

    python scripts/plot_pythia_formation.py
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    manifest = json.loads((ROOT / "results/pythia_formation.json").read_text(encoding="utf-8"))
    steps = manifest["args"]["checkpoints"]
    agg = manifest["aggregate"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(8, 3.2), constrained_layout=True)
    for key, label, color in (
        ("periodic_mass", "fixed-distance repeat", "#1f77b4"),
        ("content_mass", "variable-distance repeat (same head)", "#d62728"),
    ):
        means = [agg[f"step{s}_{key}"]["mean"] for s in steps]
        a.plot(steps, means, "o-", color=color, label=label)
    a.axhline(0.3, color="gray", ls="--", lw=1, label="ADR-0037 threshold (0.3)")
    a.set_ylabel("attention mass on the induction key")
    a.legend(frameon=False, fontsize=7)
    b.plot(steps, [agg[f"step{s}_icl_gain"]["mean"] for s in steps], "o-", color="#2ca02c")
    b.set_ylabel("in-context gain (nats)")
    for ax in (a, b):
        ax.set_xscale("symlog", linthresh=1)
        ax.set_xlim(-0.5, 2.5e5)
        ax.set_xlabel("training step")
    fig.suptitle("Pythia-70m (one training run, three sequence seeds)", fontsize=9)
    out = ROOT / "portfolio" / "figures" / "exp8_pythia_formation.png"
    fig.savefig(out, dpi=150)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()

"""Plot the ADR-0036 sweep: dead-feature rate and active features per input against dictionary size.

Reads only tracked manifests (the sweep runs of ADR-0036 and ADR-0038 and the 512 reference), so
every plotted value traces to one.

    python scripts/plot_sae_sweep.py
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RUNS = {
    64: "results/exp5_sae_n64.json",
    128: "results/exp5_sae_n128.json",
    256: "results/exp5_sae_n256.json",
    512: "results/exp5_real_activations.json",
}
DEAD_LIMIT = 0.25  # ADR-0036 criterion 1


def main() -> None:
    sizes, dead, l0 = [], [], []
    extra_points: list[tuple[int, float, float]] = []
    for n, rel in RUNS.items():
        m = json.loads((ROOT / rel).read_text(encoding="utf-8"))["per_seed_metrics"][0]
        sizes.append(n)
        for seed in (43, 44) if n < 512 else ():
            extra = ROOT / rel.replace(".json", f"_s{seed}.json")
            r = json.loads(extra.read_text(encoding="utf-8"))["per_seed_metrics"][0]
            extra_points.append((n, 100 * r["dead_rate"], r["l0_sparsity"]))
        dead.append(100 * m["dead_rate"])
        l0.append(m["l0_sparsity"])
    fig, (a, b) = plt.subplots(1, 2, figsize=(8, 3.2), constrained_layout=True)
    a.plot(sizes, dead, "o-", color="#1f77b4")
    a.axhline(100 * DEAD_LIMIT, color="gray", ls="--", lw=1, label="ADR-0036 limit (25%)")
    xs, extra_dead, extra_l0 = zip(*extra_points)
    a.plot(xs, extra_dead, "x", color="black", label="seeds 43, 44")
    b.plot(xs, extra_l0, "x", color="black", label="seeds 43, 44")
    a.set_xscale("log", base=2)
    a.set_xticks(sizes, [str(s) for s in sizes])
    a.set_xlabel("dictionary size (features)")
    a.set_ylabel("features that never fire (%)")
    a.legend(frameon=False)
    b.plot(sizes, l0, "o-", color="#d62728")
    b.axhline(32, color="gray", ls="--", lw=1, label="ADR-0036 limit (32)")
    b.set_xscale("log", base=2)
    b.set_xticks(sizes, [str(s) for s in sizes])
    b.set_xlabel("dictionary size (features)")
    b.set_ylabel("active features per input (L0)")
    b.legend(frameon=False)
    title = "Rung 5 SAE: one checkpoint, three seeds below 512 (512 is the reference run)"
    fig.suptitle(title, fontsize=9)
    out = ROOT / "portfolio" / "figures" / "exp5_sae_sweep.png"
    fig.savefig(out, dpi=150)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()

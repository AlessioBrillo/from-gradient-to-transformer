"""The one rung-status table, generated from the manifests.

portfolio/RESULTS.md carries it between ``<!-- status:begin -->`` and
``<!-- status:end -->``, and README.md carries the three rows it leads with. Verdicts are written
here; every measured number is read from a tracked manifest, so a re-run
updates both documents with one command.

    python -m src.status_table           # rewrite the blocks
    python -m src.status_table --check   # exit 1 if a block is out of date
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from pathlib import Path

BEGIN, END = "<!-- status:begin -->", "<!-- status:end -->"
LEGEND = (
    "*Brackets are the minimum and maximum over the seeds in the manifest "
    "(three unless stated), not confidence intervals.*"
)
REPO_ROOT = Path(__file__).resolve().parents[1]
#: Document -> prefix that turns a repo-relative link into a link from it.
TARGETS = {"README.md": "", "portfolio/RESULTS.md": "../"}


class Manifests:
    """Aggregate lookups that remember which manifests one table used."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.used: dict[str, dict[str, dict[str, float]]] = {}

    def stats(self, name: str, key: str) -> dict[str, float]:
        if name not in self.used:
            path = self.root / "results" / f"{name}.json"
            self.used[name] = json.loads(path.read_text(encoding="utf-8"))["aggregate"]
        return self.used[name][key]

    def mean(self, name: str, key: str, spec: str = ".2f") -> str:
        return format(self.stats(name, key)["mean"], spec)

    def span(self, name: str, key: str, spec: str = ".2f") -> str:
        """``mean [min–max]``, or the mean alone when the seeds agree at this precision."""
        s = self.stats(name, key)
        mean, low, high = (format(s[k], spec) for k in ("mean", "min", "max"))
        return mean if low == high else f"{mean} [{low}–{high}]"


def expect(flag: bool, truth: bool, what: str) -> None:
    """The wording below fits one outcome: fail loudly if a manifest now says otherwise."""
    if flag != truth:
        raise ValueError(f"{what} changed: rewrite its wording in src/status_table.py")


def rows(m: Manifests) -> list[tuple[str, str, str, str]]:
    """(rung and link, question, verdict, key result), in publication order."""
    projects = "portfolio/projects"
    ind, keys = "induction_standard", "grokking_key_frequencies"
    census = "circuit_census"
    expect(m.stats("grokking_progress_p113", "seed_pass")["max"] == 0, True, "ADR-0044 verdict")
    expect(m.stats("gpt2_selfrepair", "adr0046_pass")["mean"] == 0, True, "ADR-0046 verdict")
    expect(m.stats("gpt2_selfrepair_adr0048", "adr0048_pass")["min"] == 1, True, "ADR-0048 verdict")
    expect(m.stats("capstone_memorization", "memorizes")["min"] == 1, True, "ADR-0047 verdict")
    expect(m.stats("capstone_wd10_joint", "final_modular_acc")["min"] >= 0.9, True, "ADR-0050")
    expect(m.stats("capstone_wd01_solo", "final_modular_acc")["min"] >= 0.9, True, "ADR-0050")
    expect(m.stats("sae_copied_token", "adr0055_pass")["min"] == 1, True, "ADR-0055 verdict")
    expect(m.stats(census, "no_single_circuit_pass")["min"] == 1, True, "ADR-0052 verdict")
    expect(m.stats("circuit_origin", "init_matters_pass")["min"] == 1, True, "ADR-0056 weights")
    expect(m.stats("circuit_origin", "data_matters_pass")["max"] == 0, True, "ADR-0056 data")
    expect(m.stats("circuit_drift", "decay_drives_drift_pass")["min"] == 1, True, "ADR-0057")
    expect(m.stats("circuit_settled", "decay_moves_settled_pass")["max"] == 0, True, "ADR-0058")
    expect(m.stats(census, "copies")["min"] == 1, True, "ADR-0052: every model copies")
    return [
        (
            f"[1 Copying, periodic task]({projects}/rung-1-induction-heads/index.md)",
            "Which circuit copies a token when the distance is fixed?",
            "**One that counts positions, not an induction head**",
            f"{m.mean(ind, 'total_induction_heads', '.0f')} heads per seed, causally used "
            f"(ablation effect {m.span('exp4_standard', 'mean_ablation_effect')})",
        ),
        (
            f"[1b Copying, no shortcut]({projects}/rung-1-induction-heads/index.md)",
            "Which circuit copies a token when the distance varies?",
            "**No single one (PASS)**",
            f"Of 30 models that all copy, {m.mean(census, 'label_KV', '.0%')} relay the token "
            "through layer 1 and the rest do it otherwise; a rule written for one circuit "
            "finds it in "
            f"{m.mean(census, 'old_rule_confirms', '.0%')}. "
            "The initial weights bias which one forms; "
            f"{m.mean('circuit_drift', 'decay_drifts', '.0%')} later drift, and "
            f"{m.mean('circuit_drift', 'none_drifts', '.0%')} without weight decay; "
            "removing it once the circuit has formed shows no effect",
        ),
        (
            f"[1c Pythia-70m]({projects}/rung-1-induction-heads/index.md)",
            "When does an induction head form in a model trained on text?",
            "**PASS: by step 1000, and it is used**",
            "Removing it costs "
            f"{m.mean('pythia_ablation', 'step1000_fall_mean', '.0%')} of the in-context gain at "
            f"step 1000 and {m.mean('pythia_ablation', 'step143000_fall_mean', '.0%')} at the end",
        ),
        (
            f"[2 Grokking]({projects}/rung-2-grokking/index.md)",
            "Does the sparse Fourier circuit of Nanda et al. appear?",
            "**Reproduced**",
            f"{m.mean('grokking_nanda_p113', 'k_energy_90', '.1f')} of 56 frequencies hold 90% of "
            f"the energy; alone they give {m.mean(keys, 'nanda_keep_key', '.1%')} accuracy, and "
            f"without them {m.mean(keys, 'nanda_drop_key', '.1%')}",
        ),
        (
            f"[3 Superposition]({projects}/rung-3-superposition/index.md)",
            "How do features share dimensions as they become rarer?",
            "**Reproduced**",
            f"{m.mean('exp3_superposition_sweep', 'sparsity_0_5_n_represented', '.0f')} of 20 "
            "features kept when they are common, "
            f"{m.mean('exp3_superposition', 'n_represented', '.0f')} of 20 when they are rare",
        ),
        (
            f"[4 Circuit patching]({projects}/rung-4-circuit-patching/index.md)",
            "Do hand-written interventions agree on the head that matters?",
            "**Yes, on Rung 1's head**",
            f"Path patching {m.span('exp4_standard', 'mean_path_patch_effect')} of the logit "
            "difference",
        ),
        (
            f"[5 Sparse autoencoder]({projects}/rung-5-sae/index.md)",
            "Does a sparse dictionary describe a real residual stream?",
            "**Faithful at 64 features, mostly dead at 512**",
            f"Loss recovered {m.span('sae_fidelity', 'sae_loss_recovered', '.3f')}; "
            f"{m.mean('exp5_real_activations', 'dead_rate', '.0%')} of 512 features never fire. "
            f"{m.stats('sae_copied_token', 'sae_copied')['min']:.0%} or more of the features of "
            "the one that works follow the token about to be copied",
        ),
        (
            f"[6 Attribution patching]({projects}/rung-6-atp/index.md)",
            "Does a one-pass estimate rank GPT-2's heads like exact patching?",
            "**PASS**",
            f"Rank correlation {m.span('gpt2_atp', 'spearman', '.3f')} at "
            f"{m.mean('gpt2_atp', 'cost_ratio', '.1%')} of the cost",
        ),
        (
            f"[7 GPT-2 small]({projects}/rung-7-gpt2-small/index.md)",
            "Do the instruments work on a real pretrained model?",
            "**Yes; the 4 removal rules FAIL**",
            "Removing the heads that matter barely shows, because later heads compensate: "
            f"{m.mean('gpt2_selfrepair_adr0048', 'f_name_movers', '.0%')} of the name movers' "
            "direct effect is hidden",
        ),
        (
            f"[Capstone]({projects}/capstone/index.md)",
            "Can one transformer learn addition and copying together?",
            "**Yes, with enough weight decay (PASS)**",
            "New equations right: "
            f"{m.mean('capstone_wd10_joint', 'final_modular_acc', '.1%')} with weight decay 1.0, "
            f"{m.mean('capstone_20k', 'final_modular_acc', '.0%')} with 0.1, where it memorizes. "
            "Removing the second task also cures it",
        ),
    ]


#: The rows the README leads with; the rest is one click away.
LEAD = ("[1b ", "[2 ", "[7 ")


def render(prefix: str, root: Path = REPO_ROOT) -> str:
    """The block between the markers for a document `prefix` away from the root."""
    m = Manifests(root)
    lines = ["| Rung | Question | Verdict | Key result |", "|---|---|---|---|"]
    chosen = rows(m) if prefix else [r for r in rows(m) if r[0].startswith(LEAD)]
    for cells in chosen:
        line = "| " + " | ".join(cells) + " |"
        if prefix:
            line = line.replace("](portfolio/", "](")
            line = line.replace("](docs/", f"]({prefix}docs/")
        lines.append(line)
    tags = [f"<!-- manifest: results/{name}.json -->" for name in m.used]
    # Blank lines keep markdown-lint happy around the table.
    return "\n".join([BEGIN, "", *lines, "", LEGEND, "", *tags, "", END])


def updated(text: str, block: str) -> str:
    """`text` with its status block replaced; raises if the markers are missing."""
    start, stop = text.index(BEGIN), text.index(END) + len(END)
    return text[:start] + block + text[stop:]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="The generated rung-status table")
    parser.add_argument("--check", action="store_true", help="fail if a table is out of date")
    check = parser.parse_args(argv).check
    stale = []
    for name, prefix in TARGETS.items():
        path = REPO_ROOT / name
        old = path.read_text(encoding="utf-8")
        new = updated(old, render(prefix))
        if new != old:
            stale.append(name)
            if not check:
                path.write_text(new, encoding="utf-8")
    if check and stale:
        print(f"status-table: out of date in {', '.join(stale)}; run python -m src.status_table")
        return 1
    print(f"status-table: {'up to date' if not stale else 'rewrote ' + ', '.join(stale)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

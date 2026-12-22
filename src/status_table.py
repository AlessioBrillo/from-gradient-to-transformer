"""The one rung-status table, generated from the manifests.

README.md and portfolio/RESULTS.md carry the same table between
``<!-- status:begin -->`` and ``<!-- status:end -->``. Verdicts are written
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
    ind, fixed, fresh = "induction_standard", "exp1_induction_fixed_batches", "induction_content"
    sae = "exp5_real_activations"
    content = fresh
    expect(m.stats("grokking_progress_p113", "seed_pass")["max"] == 0, True, "ADR-0044 verdict")
    expect(m.stats("gpt2_selfrepair", "adr0046_pass")["mean"] == 0, True, "ADR-0046 verdict")
    expect(m.stats("gpt2_selfrepair_adr0048", "adr0048_pass")["min"] == 1, True, "ADR-0048 verdict")
    expect(m.stats("capstone_memorization", "memorizes")["min"] == 1, True, "ADR-0047 verdict")
    return [
        (
            f"[1 Prefix copying]({projects}/rung-1-induction-heads/index.md)",
            "Do copying heads form in a 2-layer attention-only model?",
            "**Yes, fixed-offset**",
            f"{m.mean(ind, 'total_induction_heads', '.0f')} heads per seed; copy-offset mass "
            f"{m.span(ind, 'peak_offset_mass')}, ablation effect "
            f"{m.span('exp4_standard', 'mean_ablation_effect')}, path-patch effect "
            f"{m.span('exp4_standard', 'mean_path_patch_effect')}. The copy follows the "
            "**fixed offset**: prefix-copying heads, not induction heads. Fixed batches memorize "
            f"({m.mean(fixed, 'final_val_acc', '.2%')} against "
            f"{m.mean('exp1_induction_fresh_batches', 'final_val_acc', '.1%')} validation "
            "accuracy with fresh batches)",
        ),
        (
            "[1b Content-based copying](docs/adr/0033-content-based-induction-task.md)",
            "Does the copy become content-based when the positional shortcut is removed?",
            "**Both pre-registered verdicts NEGATIVE**",
            f"Behaviour: yes (copy accuracy {m.span(content, 'copy_accuracy', '.4f')} "
            f"against a {m.span(content, 'fixed_offset_baseline', '.3f')} fixed-offset "
            "baseline). The circuit "
            "differs between seeds and the pre-registered per-head rule confirms **no** head",
        ),
        (
            f"[1c Formation in Pythia-70m]({projects}/rung-1-induction-heads/index.md) "
            "([ADR-0037](docs/adr/0037-pythia-induction-formation.md))",
            "When does an induction head appear in training, and does it match by content?",
            "**Both pre-registered verdicts pass**",
            f"Between steps 512 and {m.mean('pythia_formation', 'formation_step', '.0f')}, and by "
            "content from the start. **Causally used**: mean-ablating that head removes "
            f"{m.mean('pythia_ablation', 'step1000_fall_mean', '.0%')} of the in-context gain at "
            f"step 1000 and {m.mean('pythia_ablation', 'step143000_fall_mean', '.0%')} at the end "
            "of training, above random heads (ADR-0039); one training run",
        ),
        (
            f"[2 Grokking ★]({projects}/rung-2-grokking/index.md)",
            "Does the sparse Fourier circuit of Nanda et al. appear?",
            "**Reproduced**",
            f"Validation accuracy {m.span('grokking_nanda_p113', 'final_val_acc', '.4f')}, "
            f"embedding energy in {m.span('grokking_nanda_p113', 'k_energy_90', '.1f')} of 56 "
            f"frequencies; {m.stats('grokking_nanda_p113', 'energy_sparse')['mean'] * 3:.0f}/3 "
            "seeds sparse. The restricted-loss progress measure (ADR-0044) did not meet its "
            "pre-registered rule",
        ),
        (
            f"[3 Superposition]({projects}/rung-3-superposition/index.md)",
            "How do features pack into fewer dimensions as sparsity changes?",
            "**Phase transition reproduced**",
            f"{m.mean('exp3_superposition_sweep', 'sparsity_0_5_n_represented', '.0f')}/20 "
            "features represented when features are dense, "
            f"{m.mean('exp3_superposition', 'n_represented', '.0f')}/20 when they are sparse",
        ),
        (
            f"[4 Circuit patching]({projects}/rung-4-circuit-patching/index.md)",
            "Can a circuit be validated causally, end to end?",
            "**Yes, end to end**",
            "On Rung 1's own checkpoint: head ablation "
            f"{m.span('exp4_standard', 'mean_ablation_effect', '.4f')}, path patching "
            f"{m.span('exp4_standard', 'mean_path_patch_effect', '.4f')}",
        ),
        (
            f"[5 Sparse autoencoder]({projects}/rung-5-sae/index.md)",
            "Can a dictionary recover features from a real residual stream?",
            "**Partly: sparse, but most features dead**",
            f"{m.stats(sae, 'l0_sparsity')['mean'] / 512:.1%} of 512 features active, "
            f"{m.mean(sae, 'dead_rate', '.0%')} never fire. Pre-registered sweep (ADR-0036): a "
            f"64-feature dictionary passes ({m.mean('exp5_sae_n64', 'dead_rate', '.0%')} dead), "
            f"128 and 256 fail ({m.mean('exp5_sae_n128', 'dead_rate', '.0%')}, "
            f"{m.mean('exp5_sae_n256', 'dead_rate', '.0%')}), with the same verdicts on three SAE "
            "seeds. On two other source models "
            "(ADR-0041) 64 passes on one and fails on the other; dead-feature resampling "
            "(ADR-0043) passes on all three. Loss recovered "
            f"{m.span('sae_fidelity', 'sae_loss_recovered', '.3f')} against "
            f"{m.span('sae_fidelity', 'pca_loss_recovered', '.2f')} for a PCA of the same size "
            "(ADR-0045)",
        ),
        (
            f"[6 Attribution patching]({projects}/rung-6-atp/index.md)",
            "Does a one-pass first-order estimate rank GPT-2's heads like exact patching?",
            "**Yes** (pre-registered, ADR-0040)",
            f"Spearman {m.span('gpt2_atp', 'spearman', '.3f')} over 144 heads, "
            f"{m.mean('gpt2_atp', 'name_movers_in_atp_top10', '.0f')} of 3 name movers in its "
            f"top 10, at {m.mean('gpt2_atp', 'cost_ratio', '.1%')} of the cost. Not ACDC: no "
            "edges, no pruning; one model, one task",
        ),
        (
            f"[7 GPT-2 small]({projects}/rung-7-gpt2-small/index.md)",
            "Do the same instruments work on a real pretrained model?",
            "**Instruments validated; ablation did not reproduce**",
            "Match the Hugging Face reference; the two literature induction heads rank "
            f"{m.mean('gpt2_small_stage2', 'rank_5_5', '.0f')} and "
            f"{m.mean('gpt2_small_stage2', 'rank_6_9', '.0f')} of 144. Under zero or mean "
            "ablation, 4 of 8 pre-registered stages failed (ADR-0034, ADR-0035). One-hop path "
            "patching ranks the three name movers first to third. A self-repair check "
            "(ADR-0046) failed as written because its statistic has the wrong sign; with the "
            "sign fixed and on unseen seeds (ADR-0048) it **passes**: the name movers' direct "
            f"effect is {m.mean('gpt2_selfrepair_adr0048', 'f_name_movers', '.2f')} "
            "hidden by the full network, and unnamed heads do not behave that way",
        ),
        (
            "[Capstone: joint training](07_capstone/execution-log.md)",
            "Does one decoder-only transformer learn both tasks at once?",
            "**No: it memorizes modular addition and does not generalize**",
            f"After {m.mean('capstone_20k', 'total_steps', '.0f')} steps accuracy on the "
            f"modular training equations is "
            f"{m.mean('capstone_memorization', 'train_acc_final', '.2f')} and on held-out "
            f"ones {m.span('capstone_20k', 'final_modular_acc')}; induction accuracy is "
            f"{m.span('capstone_20k', 'final_induction_acc', '.4f')}. The same modular task "
            "alone groks (Rung 2); ADR-0047",
        ),
    ]


def render(prefix: str, root: Path = REPO_ROOT) -> str:
    """The block between the markers for a document `prefix` away from the root."""
    m = Manifests(root)
    lines = ["| Rung | Question | Verdict | Key result |", "|---|---|---|---|"]
    for cells in rows(m):
        line = "| " + " | ".join(cells) + " |"
        if prefix:
            line = line.replace("](portfolio/", "](")
            line = line.replace("](docs/", f"]({prefix}docs/")
            line = line.replace("](07_capstone/", f"]({prefix}07_capstone/")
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

# For researchers

What is reproduced, what is not, how to re-run it, and how to check or dispute a
number.

## What is and is not established

| Rung | Status | Read |
|---|---|---|
| 2 Grokking on modular addition | Reproduced on the Nanda et al. protocol and on this repository's own protocol, three seeds each, GPU | [Rung 2](../portfolio/projects/rung-2-grokking/index.md) |
| 3 Superposition | Phase transition and pentagon geometry reproduced; three-seed sparsity sweep | [Rung 3](../portfolio/projects/rung-3-superposition/index.md) |
| 4 Circuit patching | The ablation and path-patching cascade runs end to end on a real head. That head copies by position, so this validates the method, not an induction circuit | [Rung 4](../portfolio/projects/rung-4-circuit-patching/index.md) |
| 1 Prefix copying | Heads form, but the dissociation probe shows a fixed-offset copy: the periodic task admits a positional shortcut | [Rung 1](../portfolio/projects/rung-1-induction-heads/index.md), [ADR-0032](adr/0032-induction-detector-and-the-positional-shortcut.md) |
| 1b Content-based copying | Behaviour is content-based on three seeds of three, but the pre-registered per-head rule confirms no head on any seed and the circuit differs between seeds. Both verdicts are NEGATIVE (the first run said PARTIAL) | [ADR-0033](adr/0033-content-based-induction-task.md), [Honesty Ledger](../portfolio/LEDGER.md) |
| 5 Sparse autoencoder | Reproduces on synthetic activations. On real activations the 512-feature dictionary is sparse but most features are dead; a 64-feature one passes the pre-registered rule on three SAE seeds of one source model, passes on a second and fails on a third; with dead-feature resampling it passes on all three (ADR-0036, ADR-0038, ADR-0041, ADR-0043) | [Rung 5](../portfolio/projects/rung-5-sae/index.md) |
| 7 GPT-2 small | The hand-written instruments match the Hugging Face reference and rank the two induction heads of the literature first and second of 144. The ablation stages (zero or mean ablation of those heads and of the name movers) did not reproduce; one-hop path patching ranks the three name movers first to third by direct effect. Pre-registered in ADR-0034 and ADR-0035 | [Rung 7](../portfolio/projects/rung-7-gpt2-small/index.md), [ADR-0034](adr/0034-gpt2-small-real-model-test.md), [ADR-0035](adr/0035-gpt2-mean-ablation-and-direct-path-patching.md) |
| 6 Attribution patching | On GPT-2 small and the indirect-object task, the first-order estimate of every head's effect has a rank correlation of 0.964 with exact activation patching over 144 heads and puts two of three name movers in its top 10 (pre-registered, ADR-0040). Not ACDC; one model and one task | [Rung 6](../portfolio/projects/rung-6-atp/index.md), [ADR-0040](adr/0040-gpt2-attribution-patching.md) |
| 1c Pythia-70m formation | A head above the induction threshold first appears at step 1000, with the jump in in-context gain, and it matches at varying distances (pre-registered, ADR-0037). Mean-ablating the head removes 61% of the in-context gain at step 1000 and 13% at step 143000, both above random heads (ADR-0039); one training run | [Rung 1](../portfolio/projects/rung-1-induction-heads/index.md) |

Not attempted: automated circuit discovery with edges and pruning (ACDC, descoped), a sparse autoencoder on
GPT-2, and the full indirect-object circuit (stage 8 is one-hop direct path patching only).

## Known defects that are still open

- **The seeding fix and the pre-fix manifests.** Until 2026-11-16, `exp1`, `exp3`
  and `exp4` constructed the model before the per-seed `set_seed` call, so a
  seed pinned the data and the batch order but not the initial weights. The
  code is fixed and tested, and the affected experiments were re-measured on
  2026-11-17; the tracked manifests are the new ones. The old ones are kept as
  `results/*_pre_seedfix.json`, and re-running their commands today will not
  reproduce them. The re-measurement changed one verdict (the content task,
  PARTIAL to NEGATIVE) and moved two Rung 4 numbers by more than their error
  bar; see the 2026-11-12 entry of the
  [Honesty Ledger](../portfolio/LEDGER.md) and its 2026-11-17 addendum.
- **Open question on Rung 1b.** The copy is content-based on every seed, but the circuit is one head on
  one seed and a distributed group on the other two, and no head passes the frozen per-head rule. What
  the distributed groups compute is not known.
- **Phase diagram.** The protocol-ablation sweep (issue #168) was descoped on 2026-11-20
  and never produced a tracked manifest. No claim about it appears in the record.

## How a claim is backed

1. An experiment writes a **manifest** to `results/<name>.json`: seeds,
   arguments, per-seed metrics, aggregate statistics, wall clock, git SHA and
   dirty flag, device and library versions. The schema is `ResultsManifest` in
   [`src/results.py`](../src/results.py).
2. A document that states a number carries a tag in the same section:
   `<!-- manifest: results/<name>.json -->`.
3. `make verify-claims` fails if a tag does not resolve to a tracked manifest,
   if a manifest was recorded on a dirty tree, or if a tracked manifest is cited
   nowhere.
4. `make docs-audit` fails if a number in a table is not in the manifests its
   section cites, or if a sentence that was retracted reappears.

Neither check parses free prose. A number in a sentence, outside a table, is
checked only by the retracted-sentence list. That is a real limit of the method.

## Re-running

```bash
uv sync
make reproduce-quick            # every rung, reduced configuration, CPU, minutes
make reproduce-superposition    # Rung 3, full scale, CPU
make reproduce-grokking         # Rung 2, full scale; hours on CPU, use a GPU
make reproduce-gpt2             # Rung 7, GPT-2 small; ~15 minutes on CPU, needs the `real` extra
make reproduce-pythia           # Rung 1c, 20 Pythia-70m checkpoints; ~1 hour, mostly a 6 GB download
make reproduce-pythia-ablation  # Rung 1c causal test, two checkpoints; minutes on a GPU
```

The GPU rungs run on free Kaggle or Colab through one driver: see
[GPU runs](agents/gpu-runs.md). `--quick` runs write to
`results/probe_<name>_quick.json`, which is untracked on purpose, so a smoke run
cannot overwrite the record.

To check one published number: open the manifest named by the tag next to it and
read `aggregate.<metric>.mean` and `.std`, or the per-seed rows in
`per_seed_metrics`. The index of every tracked manifest, with what cites it, is
[`results/INDEX.md`](../results/INDEX.md).

## Disputing a number

If a number does not reproduce, or a sentence overstates its manifest, open an
issue with the command you ran, the commit, and the manifest you obtained. A
confirmed discrepancy becomes a dated entry in the Honesty Ledger, with credit,
and the false sentence joins the ratchet in
[`scripts/docs_audit.py`](../scripts/docs_audit.py). Independent reproductions on
different hardware are especially welcome; see
[CONTRIBUTING](../.github/CONTRIBUTING.md).

## Reusing the method

The manifest and the two checks do not depend on this project's experiments. To reuse them,
copy `src/results.py` and `scripts/docs_audit.py` (standard library plus the manifest class),
then (the [audit kit](audit-kit.md) walks through it):

- save each run as a `ResultsManifest` JSON under `results/`;
- put `<!-- manifest: results/<name>.json -->` next to every number a document quotes;
- run `python -m src.results verify` (every tag resolves to a tracked file) and
  `python scripts/docs_audit.py` (the prose and tables near a tag do not contradict it);
- list the sentences you have retracted in `STALE_CLAIMS` inside `docs_audit.py`, so they cannot return.

The lists of rungs and retracted sentences in those two files are this project's; replace them with yours.

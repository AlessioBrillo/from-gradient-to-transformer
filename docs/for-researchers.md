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

This is the method behind this repository's record, written so that you can apply it to your
own experiments in an afternoon. It is three small mechanisms. None of them is clever; what
matters is that they fail the build.

### The problem it solves

A results document drifts. A number is copied once and the run is re-done; a sentence says
"not yet tested" after the test ran; a verdict is written before the data exists. Reading the
text again does not catch this, because the text is internally consistent. This repository
went through sixteen audits that found exactly this, and each is in the
[Honesty Ledger](../portfolio/LEDGER.md).

### 1. A manifest for every run

Each run writes one JSON file under `results/`, through `ResultsManifest` in
[`src/results.py`](../src/results.py). It records the experiment name, the seeds, the
arguments, one metric dictionary per seed, the aggregate (mean, std, min, max, n), the device,
the wall clock, and the **git SHA plus a `git_dirty` flag**.

Rule: a manifest with `git_dirty: true` or `git_sha: unknown` is not evidence. Re-run it from a
clean clone; never edit those fields.

### 2. A tag next to every number

Wherever a document quotes a result, put the manifest beside it:

```markdown
Validation accuracy 0.9999 ± 0.0002 on 3/3 seeds.
<!-- manifest: results/grokking_nanda_p113.json -->
```

`python -m src.results verify` fails if a tag points at a file that is not tracked, if a
manifest is dirty, or if a number cannot be traced. In LaTeX use a `% manifest: results/<name>.json`
line.

### 3. A ratchet on the prose

[`scripts/docs_audit.py`](../scripts/docs_audit.py) has four parts, each born from a real
failure:

| Part | What it fails on |
|---|---|
| `STALE_CLAIMS` | a sentence you retracted comes back. Add `(file, sentence, what replaced it, date)` every time you correct the record |
| `REQUIRED_MANIFESTS` | a current-facing document states a result but names no manifest |
| numbers against manifests | a table cell near a tag disagrees with the manifest's value |
| `results/INDEX.md` | a manifest is tracked but nobody indexed it, or an index row points at nothing |

Add a `STALE_CLAIMS` entry the moment you fix a wrong sentence; that is the whole discipline.

### 4. Pre-register, then run

Before writing the experiment code, commit an ADR (`docs/adr/NNNN-*.md`) that fixes the
configuration, the pass criteria and what a FAIL would mean. Then write the code, run it from a
clean clone, and publish the verdict **even when it is negative**. Four of the eight GPT-2
stages here failed and are reported as failures ([ADR-0034](adr/0034-gpt2-small-real-model-test.md),
[ADR-0035](adr/0035-gpt2-mean-ablation-and-direct-path-patching.md)). An ADR is never edited
after its run: a correction is a new, dated ADR.

### 5. A ledger for corrections

One file, newest first, one entry per audit: what was wrong, how it was found, what changed,
and the trend. Do not delete entries. The point is to see whether problems are caught faster or
accumulate.

### Adopting it

1. Copy `src/results.py` and `scripts/docs_audit.py` (standard library plus the manifest class).
2. Replace the rung lists and `STALE_CLAIMS` inside them with your own.
3. Make `python -m src.results verify` and `python scripts/docs_audit.py` steps of your CI. A
   check that is not in CI is a suggestion.

### Pitfalls we hit

- **An untagged section is not checked.** The number audit only reads tables in sections that
  carry a tag. Tag the section, not just one cell.
- **Head names read as numbers.** `9.9` in a table is parsed as a float; write `L9H9`.
- **A tag proves some evidence exists, not that it is the evidence for that number.** That is
  why part three compares the values.
- **A verdict written before the data.** Keep the ADR and the run in separate commits, ADR
  first.
- **A seed that does not pin the model.** Two commands of one configuration disagreed because
  the run seed did not seed the initial weights ([Ledger, 2026-11-12](../portfolio/LEDGER.md)).
  Re-run the same command twice before trusting it.
- **Ledger and results in one file.** They were split on 2026-11-20 so that the results page
  starts with results.

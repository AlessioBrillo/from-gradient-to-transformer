# For researchers

What is reproduced, what is not, how to re-run it, and how to check or dispute a
number.

## What is and is not established

The status table is [RESULTS](../portfolio/RESULTS.md), generated from the run records. In short:

- **Replicates the literature:** grokking with a sparse Fourier circuit (Rung 2), the superposition transition
  and pentagon (Rung 3), formation and causal use of an induction head in Pythia-70m (Rung 1c), the direct
  effects and the self-repair of GPT-2's name movers (Rung 7).
- **New here, small scale:** thirty small models that copy equally well with different circuits, in shares with
  intervals, and a third of them changing circuit while they train (Rung 1b, ADR-0052); a head whose direct and total effects have opposite signs, with the heads that undo it
  (Rung 6).
- **Settled by a two by two:** the joint capstone memorizes addition only when weak weight decay and a second task
  coincide; changing either one is enough (ADR-0050).
- **Failed as pre-registered:** the per-head rule of the content task (ADR-0033) and the two-circuit account of
  it (ADR-0051), the ablation thresholds on GPT-2 (ADR-0034, 0035), the first self-repair statistic
  (ADR-0046), the restricted-loss rule for grokking (ADR-0044), the sparse-in-function rule for
  the capstone (ADR-0053) and the naming test of dictionary features (ADR-0049).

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
- **Rung 1b.** ADR-0057 removed weight decay from the first step, and that also changed which circuit formed. Whether decay moves a
  circuit that has settled needs both arms to start from the same weights at epoch 250. ADR-0056 trained no pair twice, so
  the noise of the GPU is not measured.
- **"K-composition score".** The metric of that name in the manifests measures composition through the query.
  See the 2026-12-23 entry of the [Honesty Ledger](../portfolio/LEDGER.md).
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
make fetch-census measure-circuit-census  # Rung 1b census: published weights, about half an hour on a CPU, compared with the record
make fetch-circuit-origin measure-circuit-origin  # Rung 1b, what decides the circuit: published weights, about 15 minutes
make reproduce-copy-channels    # Rung 1b circuits, on downloaded checkpoints; under a minute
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

Start with [Break the instrument](../notebooks/break_the_instrument.ipynb), a notebook that runs in the browser
([Colab](https://colab.research.google.com/github/AlessioBrillo/from-gradient-to-transformer/blob/main/notebooks/break_the_instrument.ipynb))
in a couple of minutes: four measurements that were wrong here, and the check that exposes each. The rest is bookkeeping, and
what matters is that it fails the build:

1. **A record for every run.** `ResultsManifest` in [`src/results.py`](../src/results.py) writes seeds, arguments, metrics per
   seed, device, commit and whether the tree was clean. A record from a dirty tree is not evidence: run it again, never edit
   the field.
2. **A tag next to every number**, `<!-- manifest: results/<name>.json -->` (in LaTeX a `% manifest:` line).
   `python -m src.results verify` fails on a missing, untracked or dirty record.
3. **Numbers checked against records.** [`scripts/docs_audit.py`](../scripts/docs_audit.py) compares the tables with the records
   they cite. Better still, generate the table from the records, as [`src/status_table.py`](../src/status_table.py) does.
4. **Retracted sentences stay retracted.** Each goes into [`scripts/retracted.json`](../scripts/retracted.json) with the reason,
   and is searched in every public document and notebook.
5. **Rules before runs.** An [ADR](adr/README.md) with the configuration, the rule and the meaning of a FAIL is committed before
   the code. After the run it is not edited; a correction is a new one. Work the rule on numbers you already know, and compute
   how often it would pass if you are right: a rule can fail for lack of data.
6. **A ledger of corrections**, newest first, nothing deleted.

To adopt it, copy `src/results.py`, `scripts/docs_audit.py` and `scripts/retracted.json`, replace the document lists and the
sentences with yours, and run both checks in your CI.

What still goes wrong: a tag proves that *some* evidence exists, a section without a tag is not checked, a number copied into a
dozen files keeps its old value in one of them, and no check reads the meaning of a sentence.

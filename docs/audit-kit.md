# Audit kit: keep a research repository's claims honest

This is the method behind this repository's record, written so that you can apply it to your
own experiments in an afternoon. It is three small mechanisms. None of them is clever; what
matters is that they fail the build.

## The problem it solves

A results document drifts. A number is copied once and the run is re-done; a sentence says
"not yet tested" after the test ran; a verdict is written before the data exists. Reading the
text again does not catch this, because the text is internally consistent. This repository
went through fifteen audits that found exactly this, and each is in the
[Honesty Ledger](../portfolio/LEDGER.md).

## 1. A manifest for every run

Each run writes one JSON file under `results/`, through `ResultsManifest` in
[`src/results.py`](../src/results.py). It records the experiment name, the seeds, the
arguments, one metric dictionary per seed, the aggregate (mean, std, min, max, n), the device,
the wall clock, and the **git SHA plus a `git_dirty` flag**.

Rule: a manifest with `git_dirty: true` or `git_sha: unknown` is not evidence. Re-run it from a
clean clone; never edit those fields.

## 2. A tag next to every number

Wherever a document quotes a result, put the manifest beside it:

```markdown
Validation accuracy 0.9999 ± 0.0002 on 3/3 seeds.
<!-- manifest: results/grokking_nanda_p113.json -->
```

`python -m src.results verify` fails if a tag points at a file that is not tracked, if a
manifest is dirty, or if a number cannot be traced. In LaTeX use a `% manifest: results/x.json`
line.

## 3. A ratchet on the prose

[`scripts/docs_audit.py`](../scripts/docs_audit.py) has four parts, each born from a real
failure:

| Part | What it fails on |
|---|---|
| `STALE_CLAIMS` | a sentence you retracted comes back. Add `(file, sentence, what replaced it, date)` every time you correct the record |
| `REQUIRED_MANIFESTS` | a current-facing document states a result but names no manifest |
| numbers against manifests | a table cell near a tag disagrees with the manifest's value |
| `results/INDEX.md` | a manifest is tracked but nobody indexed it, or an index row points at nothing |

Add a `STALE_CLAIMS` entry the moment you fix a wrong sentence; that is the whole discipline.

## 4. Pre-register, then run

Before writing the experiment code, commit an ADR (`docs/adr/NNNN-*.md`) that fixes the
configuration, the pass criteria and what a FAIL would mean. Then write the code, run it from a
clean clone, and publish the verdict **even when it is negative**. Four of the eight GPT-2
stages here failed and are reported as failures ([ADR-0034](adr/0034-gpt2-small-real-model-test.md),
[ADR-0035](adr/0035-gpt2-mean-ablation-and-direct-path-patching.md)). An ADR is never edited
after its run: a correction is a new, dated ADR.

## 5. A ledger for corrections

One file, newest first, one entry per audit: what was wrong, how it was found, what changed,
and the trend. Do not delete entries. The point is to see whether problems are caught faster or
accumulate.

## Adopting it

1. Copy `src/results.py` and `scripts/docs_audit.py` (standard library plus the manifest class).
2. Replace the rung lists and `STALE_CLAIMS` inside them with your own.
3. Make `python -m src.results verify` and `python scripts/docs_audit.py` steps of your CI. A
   check that is not in CI is a suggestion.

## Pitfalls we hit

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

See also [For researchers](for-researchers.md) for what this repository reproduces and how to
dispute a number.

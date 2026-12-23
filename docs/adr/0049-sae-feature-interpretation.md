---
adr: 0049
title: Ask what the live SAE features encode, and whether they are more nameable than PCA axes
date: 2026-12-22
status: ACCEPTED, run pending
phase: 5
tags: [type/ledger, phase/5]
---

## Context

Rung 5 so far counts features: how many are active, how many are dead, how much variance and
behaviour the dictionary preserves (ADR-0036, 0043, 0045). None of that says what a live feature
*is*. A dictionary can reconstruct well with features nobody can name. The residual stream here
comes from a two-layer attention-only model on the periodic copy task; the only things an
observer can read off an input position are the **current token** and the **position**, so those
are the labels a feature can be tested against. This ADR is committed before the measurement
code exists.

## Decision

### Runs

The dictionaries of ADR-0045: 64 features, dead-feature resampling every 200 epochs, SAE seed 42,
source-model seeds 0, 1 and 2, trained again (their weights were not saved). CPU. Manifest:
`results/sae_features.json`, one row per source model.

### Measure

Held-out periodic-task sequences (data seed 1000 + model seed, 2000 sequences, every position),
the input of `ln_final` as in ADR-0045. For a column `a` of activations (a dictionary feature, or a
principal-component score) and a label with `K` groups over `N` positions, the **adjusted
eta-squared** is

`1 − (1 − η²) (N − 1) / (N − K)`, with `η² = between-group sum of squares / total sum of squares`.

It is computed for two labels: the current token (K up to the vocabulary size) and the position.
The adjustment removes the bias of many small groups. A column is **explained** if the larger of
its two adjusted values is at least **0.5**. A feature is **live** if it is non-zero on at least one
held-out position; a column with zero variance has no value and is not live.

The baseline is the 64 principal components of the same harvested activations (the number of
axes matches the dictionary size), fitted as in ADR-0045; all 64 are live by construction.

For each model, `s_sae` and `s_pca` are the fractions of live columns that are explained.

### Verdicts

Two, reported separately:

1. **Nameable:** PASS if `s_sae ≥ 0.5` on all three source models.
2. **More than PCA:** PASS if `s_sae > s_pca` on at least **2 of 3** source models.

A FAIL of the first says that most live features are not accounted for by the token or the
position, which is not the same as being uninterpretable: they may track the copy structure of the
task. A FAIL of the second says the dictionary's axes are no more nameable than a plain linear
basis of the same size.

### Limits

Two labels only; a feature that encodes a relation between positions (such as "the token at the
copy offset") scores low here by construction. One task, one SAE seed, held-out sequences drawn
from the training distribution. The report lists the explained and unexplained counts, not a
judgement of meaning.

## Run

Not run yet. A first attempt on 2026-12-22 was stopped at 25% of the first model because the host
was saturated by other jobs (65 s per epoch against 2 s on an idle machine, about 1.5 hours in
total when idle). Nothing is reported from it: `uv run python -m src.experiments.exp5_features`
from a clean tree, then the Ledger entry and the manifest.

## What is reported

The manifest, a Ledger entry, the Rung 5 page and the status table.

## What would change this ADR

Nothing after the run. A correction is a new dated ADR that supersedes this one.

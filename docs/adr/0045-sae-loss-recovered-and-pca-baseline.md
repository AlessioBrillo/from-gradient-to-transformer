---
adr: 0045
title: Ask whether the SAE reconstruction preserves the model's behaviour, and beats PCA
date: 2026-12-19
status: ACCEPTED
phase: 5
tags: [type/ledger, phase/5]
---

## Context

Rung 5 reports mean squared error, variance explained, active features and dead features of the
SAE on the final residual stream. None of these says whether the model still behaves the same
when it reads the reconstruction instead of the stream, and variance explained has no baseline: a
plain linear projection might do as well. This ADR is committed before the measurement code
exists.

## Decision

### Runs

The 64-feature dictionary with dead-feature resampling of ADR-0043 (`--resample-dead-every 200`,
all other arguments as there), SAE seed 42, on source-model seeds 0, 1 and 2. The dictionaries are
trained again (their weights were not saved). Manifest: `results/sae_fidelity.json`, one row per
source model. CPU.

### Measures

Evaluation sequences are periodic-task sequences drawn with a data seed (1000 + model seed) that
the SAE never saw. Cross-entropy is measured only on the positions of the second half of each
sequence, where the next token is determined. The input of `ln_final` is replaced by:

- the stream itself (**clean**),
- zeros (**zero**),
- the SAE reconstruction (**sae**),
- the reconstruction by the top k principal components plus the mean (**pca**), with PCA fitted
  on the same harvested activations as the SAE and k the SAE's mean active features per input,
  rounded.

**Loss recovered** = (CE_zero − CE_x) / (CE_zero − CE_clean), for x in {sae, pca}.

### Verdicts

Two, reported separately:

1. **Fidelity:** PASS if the SAE's loss recovered is at least **0.95** on all three source models.
2. **Against PCA:** PASS if the SAE's loss recovered is strictly greater than PCA's at the same k
   on at least **2 of 3** source models.

A FAIL of the first says the variance-explained figure overstates how faithful the
reconstruction is. A FAIL of the second says that on this stream the sparse dictionary is not a
better reconstruction than a linear projection of the same size, which is not a statement about
whether its features are interpretable.

### Limits

One stream, one task, one SAE seed. PCA with k components spends k real numbers per input, the
SAE k numbers plus the choice of which features; the comparison matches the numbers, not the
bits.

## What is reported

The manifest, a Ledger entry and the Rung 5 page.

## What would change this ADR

Nothing after the first run. A correction is a new dated ADR that supersedes this one.

---
adr: 0036
title: Ask whether a smaller dictionary removes the dead features of the Rung 5 sparse autoencoder
date: 2026-12-06
status: ACCEPTED
phase: 5
tags: [type/ledger, phase/5]
---

## Context

Rung 5 trains a sparse autoencoder (SAE) on the residual stream of Rung 1's trained
checkpoint (`results/exp5_real_activations.json`, re-measured 2026-11-17). The dictionary has
512 features on a 64-dimensional stream, 8 times wider. The run reconstructs almost perfectly
and is sparse, but most of the dictionary is unused:

| Measure | Value |
|---|---|
| Fraction of variance explained | 0.99998 |
| Active features per input (L0) | 19.0 of 512 |
| Features that never fire | 66% |

The Rung 5 page says "the dictionary is too wide, not too small" and calls the size the open
question. That is a hypothesis, not a result: no other size was ever run. This ADR fixes, before
any run, what would count as evidence for it. It does not claim the features are interpretable;
that is a separate question that no number in this repository answers.

## Decision

Train the same SAE at three smaller dictionary sizes **N = 64, 128 and 256** features (1, 2 and 4
times the stream width), changing nothing else: the same source checkpoint, activations, loss,
learning rate, epochs and SAE seed as the 512 run. The 512 run is the reference and is not re-run.

### Fixed configuration

- Source: the checkpoint `exp1_checkpoint_seed0.pt` of the 2026-11-17 standard-scale run
  (git 191cde3, epoch 3000, task `periodic`, `d_model` 64), validated by
  `--source-model-seed 0 --source-git-sha 191cde3 --source-epochs 3000`.
- SAE: `--l1-coeff 0.001 --lr 0.001 --epochs 1000 --num-samples 50000 --batch-size 256`
  (the defaults of the reference run), SAE seed **42**.
- One manifest per size, `results/exp5_sae_n64.json`, `exp5_sae_n128.json` and
  `exp5_sae_n256.json`, written from a clean clone (`git_dirty: false`).

### Verdict

A size **N passes** if all three hold on its manifest:

1. dead-feature rate (`dead_rate`) is at most **0.25**;
2. fraction of variance explained is at least **0.99**;
3. active features per input (`l0_sparsity`) is at most **32**, half of the stream width.

The sweep is **PASS** if at least one of the three sizes passes, and **FAIL** if none does.
Reported without a criterion: all three measures for every size next to the 512 reference, and
whether the dead-feature rate falls as the dictionary shrinks.

### What a result does and does not say

- A PASS says that a dictionary of that size reconstructs the stream, is sparse, and is mostly
  used. It does not say the features mean anything.
- The sweep has **one SAE seed on one source checkpoint**, because the 512 reference is one
  run and a run takes hours on CPU. It cannot support "robust across seeds"; the Ledger entry
  says "single seed" next to every number.
- A FAIL means that a smaller dictionary does not remove the dead features on this checkpoint,
  and that the explanation in the Rung 5 page is wrong or incomplete. It is published as such.

## What is reported

The three manifests, a Ledger entry with PASS or FAIL as measured, a figure of dead-feature rate
and L0 against dictionary size (`make figures`), the Rung 5 row of `portfolio/RESULTS.md`, and
the skill tree line for the SAE (`[~]`), which changes only if the sweep passes.

## What would change this ADR

Nothing after the first run. If a size turns out to be ill-posed rather than failed, the
correction is a new dated ADR that supersedes this one and keeps it visible.

## Not in scope

More seeds, other checkpoints, other sparsity coefficients, a feature-level interpretability
study and a browsable dashboard (descoped, see the descope register).

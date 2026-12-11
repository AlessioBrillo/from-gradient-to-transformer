---
adr: 0041
title: Repeat the ADR-0036 dictionary-size sweep on two more source checkpoints
date: 2026-12-11
status: ACCEPTED
phase: 5
tags: [type/ledger, phase/5]
---

## Context

ADR-0036 and ADR-0038 swept the dictionary size on three SAE seeds but on **one source
checkpoint** (`exp1_checkpoint_seed0.pt`): the seeds vary the SAE, not the model whose residual
stream it reads. The same standard-scale run left two more checkpoints on disk, from model
seeds 1 and 2. This ADR is committed before any SAE is trained on them. ADR-0036 and ADR-0038
and their verdicts are not modified.

## Decision

Train the SAE at N = 64, 128 and 256 on the activations of `exp1_checkpoint_seed1.pt` and
`exp1_checkpoint_seed2.pt` of the 2026-11-17 standard-scale run (git 191cde3, epoch 3000, task
`periodic`, `d_model` 64), validated by `--source-model-seed <1|2> --source-git-sha 191cde3
--source-epochs 3000`. Everything else is the ADR-0036 configuration: `--l1-coeff 0.001
--lr 0.001 --epochs 1000 --num-samples 50000 --batch-size 256`, SAE seed **42**. One manifest per
size and checkpoint, `results/exp5_sae_n<N>_m<model seed>.json`, from a clean clone
(`git_dirty: false`). The 512 reference is not re-run on these checkpoints, so the comparison
of the dead rate with the 512 dictionary is not repeated.

### Verdict

A size **passes on a checkpoint** by the three ADR-0036 criteria (dead rate at most 0.25,
variance explained at least 0.99, L0 at most 32). The 64-feature result is **robust across
source models** if it passes on model seeds 0 (ADR-0036), 1 and 2. If it passes on some and not
others it is reported as checkpoint-dependent. The 128 and 256 verdicts are reported the same
way.

### Limits

Three models of one run, one task (`periodic`) and one SAE seed per new model. All three
checkpoints share a training script and recipe, so this is not a test across architectures or
tasks.

## What is reported

The six manifests, the Rung 5 section of `portfolio/RESULTS.md`, and a Ledger entry.

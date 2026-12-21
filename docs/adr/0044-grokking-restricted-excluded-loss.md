---
adr: 0044
title: Ask whether the Fourier circuit forms before validation accuracy jumps
date: 2026-12-19
status: ACCEPTED
phase: 3
tags: [type/ledger, phase/3]
---

## Context

Rung 2 shows that the final P=113 model uses a sparse Fourier embedding. It does not show
**when** that circuit forms: the recorded progress measures are embedding sparsity and weight
norm. Nanda et al. (2023) use two loss-based measures on the logits, restricted and excluded
loss. The committed checkpoints are final-state only, so the runs have to be trained again with
snapshots. This ADR is committed before the measurement code exists.

## Decision

### Runs

The Nanda protocol of Rung 2 (`--protocol nanda --modulus 113 --full-batch`), seeds 0, 1, 2, on
CPU, **15000 epochs** (the slowest recorded seed generalised at epoch 6386; the learning rate is
constant, so this is a prefix of the 40000-epoch schedule). The logits on all P² inputs are
measured every 100 epochs. CPU runs are not bit-equal to the GPU ones and get their own manifest,
`results/grokking_progress_p113.json`.

### Measures

- **Key frequencies:** the `k_energy_90` strongest embedding frequencies of the model at the last
  epoch, held fixed for every snapshot.
- For each output class, the logits over the (a, b) grid are projected on
  cos(2πk(a+b)/P) and sin(2πk(a+b)/P) for the key k.
- **Restricted loss:** cross-entropy on the validation pairs of the logits that keep only the
  per-class mean and those projections.
- **Excluded loss:** cross-entropy on the training pairs of the logits with those projections
  removed.

### Verdict

Per seed, with t_mem the first snapshot with training accuracy at least 0.99 and t_gen the first
with validation accuracy at least 0.99:

1. **Restricted leads:** the first snapshot after t_mem where restricted loss is at most half its
   value at t_mem comes **strictly before** the first one where validation loss is at most half its
   value at t_mem.
2. **Excluded rises:** at the last snapshot at or before t_gen / 2, excluded loss is at least
   **10 times** the training loss.

A seed passes if both hold. A seed that never reaches t_mem or t_gen fails. **PASS** if at least
**2 of 3** seeds pass, otherwise **FAIL**.

The reading, fixed now: a PASS says the key-frequency circuit is already contributing before the
validation jump on this protocol. A FAIL says these two measures do not show it here; it does not
change the Rung 2 verdict, which is about the final model.

### Limits

Key frequencies are chosen from the final model, so restricted loss is defined with hindsight, as
in the source paper. One modulus, one protocol, 100-epoch resolution.

## What is reported

The manifest, a figure, a Ledger entry and the Rung 2 page.

## What would change this ADR

Nothing after the first run. A correction is a new dated ADR that supersedes this one.

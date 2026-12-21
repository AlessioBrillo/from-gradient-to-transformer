---
adr: 0047
title: Ask whether the joint capstone model memorizes modular addition or never fits it
date: 2026-12-21
status: ACCEPTED
phase: 7
tags: [type/ledger, phase/7]
---

## Context

The capstone trains one decoder-only transformer on modular addition and induction. After 20000
steps its induction accuracy sits at the plateau of the 2000-step run and its modular accuracy on
held-out equations is about 0.17 (`results/capstone_20k.json`), against 1.0 for the same task alone.
The record calls this a dissociation and does not say what kind. Two readings differ in what they
imply. If the model fits the modular **training** equations and fails on the held-out ones, it
memorizes and has not (yet) grokked, as the solo run did for thousands of steps. If it does not even
fit the training equations, the problem is optimization or interference, not grokking's delay. The
joint run used weight decay 0.1; the solo protocol that groks uses 1.0. That difference is noted and
is **not** tested here. This ADR is committed before the measurement code exists.

## Decision

### Measurement

For each of the three seeds, each of the twenty committed checkpoints (steps 1000 to 20000, from
`results/remote/capstone-20k/output3`), with the model in evaluation mode: the accuracy of the
logits at position 1 on the modular **training** equations and on the **validation** equations. The
split is the one `exp6_capstone.make_modular_addition_data` draws for that seed (P = 113, train
fraction 0.3). Only the first two tokens are fed to the model, which is causal and reads nothing
after position 1. CPU, seconds.

### Instrument gate

At step 20000 the validation accuracy measured here must equal the manifest's `final_modular_acc`
of that seed to within 0.01. If it does not on any seed, the run is invalid and no verdict is
reported.

### Verdict

A seed **memorizes** if its training accuracy at step 20000 is at least **0.9**. **PASS** if at least
**2 of 3** seeds memorize. Otherwise **FAIL**. Also reported without a criterion: the first
checkpoint at which training accuracy reaches 0.9, and the training and validation accuracy at every
checkpoint.

The reading, fixed now: a PASS says the dissociation is a failure to generalize within this budget,
not a failure to fit, and that the run cannot separate it from a slow grokking. A FAIL says the joint
model does not fit the modular training set, so the dissociation is not grokking's delay.

### Limits

Final-state and 1000-step-resolution checkpoints of one run per seed; accuracy only, not the
mechanism; no intervention, so it does not say why. The weight decay difference is a hypothesis for a
later ADR, not a finding.

## What is reported

The manifest `results/capstone_memorization.json`, a figure, a Ledger entry and the capstone
execution log.

## What would change this ADR

Nothing after the first run. A correction is a new dated ADR that supersedes this one.

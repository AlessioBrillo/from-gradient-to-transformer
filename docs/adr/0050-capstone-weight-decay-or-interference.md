---
adr: 0050
title: Ask whether weight decay or the second task keeps the capstone from generalizing
date: 2026-12-23
status: ACCEPTED, run pending
phase: 7
tags: [type/ledger, phase/7]
---

## Context

ADR-0047 showed that the joint capstone model memorizes modular addition: training accuracy 1.00,
held-out accuracy about 0.17 after 20000 steps. Two causes are confounded. The joint run used weight
decay 0.1 where the protocol that groks uses 1.0, and it trained a second task at the same time. At
learning rate 3e-4 a weight that gets no gradient shrinks with a time constant of 1/(lr · wd) steps:
about 33000 steps at 0.1, longer than the run, and about 3300 at 1.0. Changing only the weight decay
could not tell a cure from a budget effect, so the design is a two by two. The earlier "retune"
probes cannot help: they were 500 steps from scratch, with both tasks still at chance in every arm.
This ADR is committed before the runs.

## Decision

### Arms

Everything as in `configs/capstone.yaml`, 20000 steps, seeds 0, 1 and 2, GPU.

| Arm | Weight decay | Induction loss weight | Manifest |
|---|---|---|---|
| joint, 0.1 | 0.1 | 1 | the published `capstone_20k` run, not repeated |
| joint, 1.0 | 1.0 | 1 | `capstone_wd10_joint` |
| solo, 0.1 | 0.1 | 0 | `capstone_wd01_solo` |
| solo, 1.0 | 1.0 | 0 | `capstone_wd10_solo` |

In a solo arm the induction batches are still drawn and stepped with a zero loss, so all arms have
the same number of optimizer steps, decay steps and modular batches.

### Verdicts

"Generalizes" means held-out modular accuracy of at least **0.9** at step 20000.

1. **Weight decay is enough:** PASS if joint, 1.0 generalizes on at least 2 of 3 seeds.
2. **Removing the second task is enough:** PASS if solo, 0.1 generalizes on at least 2 of 3 seeds.

Solo, 1.0 is the control. If it does not generalize on at least 2 of 3 seeds, the budget is too short
for this model, and a FAIL of either verdict says nothing about its cause.

Reported without a criterion: whether joint, 1.0 still learns induction (accuracy at least 0.49, where
about 0.50 is the most this task allows, because the first half of each sequence is random), and
the energy criterion on the embedding.

### Limits

Two values of weight decay, one learning rate, one budget. The reference arm ran at an earlier commit.

## What would change this ADR

Nothing after the runs. A correction is a new dated ADR that supersedes this one.

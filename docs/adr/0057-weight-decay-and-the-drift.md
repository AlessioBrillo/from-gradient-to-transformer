---
adr: 0057
title: Ask whether weight decay makes a copy circuit drift while the behaviour stays
date: 2026-12-28
status: ACCEPTED
phase: 7
tags: [type/ledger, phase/7]
---

## Context

In the census of ADR-0052 eleven models ended with another label than at epoch 250, although they already copied. In all of them the
query of layer 2 took over part of the work. A label changes when an accuracy crosses 0.9, so it can jump on a small change; and nothing
says why the circuit moves. Weight decay is a candidate: once the loss is near zero it is the main force left on the weights.

Heads that change role during training are known in larger models (Xu 2026; Tigges et al. 2024). The question here is about the cause.

**Exploration, declared.** On the saved weights of the census, with 128 sequences, I measured the accuracy with layer 1 kept in key and value,
that is **without the query**, at epochs 250 and 3000. It falls by 0.24 to 0.73 in ten models and by at most 0.10 in the other twenty. The
threshold below sits in that gap.

## Decision

### Models

Thirty twins of the census: the same initial weights (seeds 100 to 129), the same generator seed for the data, the same configuration, and
**weight decay 0** instead of 0.1. 3000 epochs, saved at 250, 500, 1000, 2000 and 3000. The other arm is the census itself, already trained.

### Measure

On the 1024 sequences of ADR-0052 (data seed 1052), for both arms: *fall* = accuracy without the query at epoch 250 minus the same at epoch
3000. A model **drifts** if its fall is at least **0.2**. A pair counts if both models have an intact accuracy of at least 0.95 at both epochs.

### Instrument gate

The gate of ADR-0052 on both arms, and at least 25 pairs that count. Otherwise no verdict is reported.

### Verdict

**Weight decay drives the drift:** PASS if fewer models drift without weight decay and the two-sided exact sign test on the pairs where only one
drifts gives p below 0.05.

With ten models drifting at 0.1, this passes if all ten stop and at most two others start; or if at least eight stop and at most one starts.

**How often this passes if I am right.** Simulated on 30 pairs with a drift rate of 11 in 30 in the first arm: 0.98 if no model drifts
without decay, 0.81 if 5% do, 0.57 if 10% do. With 15 pairs, the first design, it would have been 0.49 at best.

### Reported without a verdict

The fall of every pair; the number of pairs with the same family at epoch 250; the norm of the weights at each saved epoch; the old rule of
ADR-0033 on the twins.

### Limits

The first arm was seen before this rule was written, so the run does not confirm *how often* circuits drift on new seeds: it asks what changes
when decay is removed. The twins see the same data only if the library and the kind of GPU draw the same random numbers; both are recorded and
compared with the census (torch 2.11.0+cu130 on a T4). A PASS says that decay is needed at this learning rate and length, not how it acts. A
FAIL may mean another cause or too few drifting models.

## What would change this ADR

Nothing after the run. A correction is a new dated ADR that supersedes this one.

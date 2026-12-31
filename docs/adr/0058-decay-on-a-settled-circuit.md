---
adr: 0058
title: Ask whether weight decay moves a copy circuit that has already formed
date: 2026-12-29
status: ACCEPTED
phase: 7
tags: [type/ledger, phase/7]
---

## Context

ADR-0057 passed: with weight decay ten circuits of thirty drift, without it one does. But decay was removed from the first step, and
in seven pairs the model without it had formed another circuit by epoch 250. Six of the ten drifting models were in those pairs. The run could
not say whether decay moves a circuit that is already there.

Here both arms start from the same trained weights and differ only afterwards.

**Exploration, declared.** On the saved weights of the census, with 128 sequences, drift is slow: 5 models have drifted at epoch 1000, 8 at
2000 and 10 at 3000. So the run goes to epoch 3000. Drift was more common among the models that do not need the value (6 of 8) than among
the others (4 of 22).

## Decision

### Models

The starting points are models of ADR-0056 at epoch 250. Nobody has seen them after that epoch. The choice uses only their family there,
from `results/circuit_origin.json`: for each of the twelve initial weights, the two lowest data seeds whose model does without the value and
the lowest whose model needs it, where they exist. That gives **28 models**, 18 without the value and 10 with it.

Each is continued from epoch 250 to 3000 twice: with **weight decay 0.1** and with **0**. Both arms start from the same weights, an empty
optimizer state (it was not saved), the learning rate of epoch 250 on the same cosine schedule, and the same new batches (generator seed 1058).
Weights are saved at epochs 250, 300, 500, 1000, 2000 and 3000. Everything else is ADR-0052.

### Measure

As in ADR-0057, on 1024 new sequences (data seed 1058). *Fall* = accuracy with layer 1 kept in key and value, that is without the query, at
epoch 250 minus the same at epoch 3000. A model **drifts** if its fall is at least **0.2**. A pair counts if both arms have an intact accuracy of at
least 0.95 at both epochs.

### Instrument gate

The gate of ADR-0052 on every model. The two arms have identical weights at epoch 250, equal to those of ADR-0056. At least 24 pairs count. At
least 6 models drift with decay: with fewer there is nothing to explain. Otherwise no verdict is reported.

### Verdict

The models of one initialization are not independent, so the unit is the initialization. For each of the twelve, take the number of its
models that drift with decay minus the number that drift without. The statistic is the sum; its null distribution comes from all 4096 ways
of flipping the twelve signs.

**Weight decay moves a settled circuit:** PASS if the sum is positive and the two-sided p-value is below 0.05.

**How often this passes if I am right.** Simulated on the 28 models, 1500 repetitions. The two numbers are for models of one initialization
that are independent, and for a latent correlation of 0.49 between them.

| Drift with decay (without the value, with it) | None drifts without decay | A quarter as many | Half as many | Equally many |
|---|---|---|---|---|
| 75%, 18%, as in the census | 1.00, 1.00 | 0.83, 0.90 | 0.39, 0.48 | 0.01, 0.00 |
| 50%, 10% | 0.88, 0.71 | 0.45, 0.49 | 0.15, 0.17 | 0.01, 0.00 |
| 35%, 10% | 0.57, 0.35 | 0.23, 0.21 | 0.09, 0.07 | 0.01, 0.00 |

So a FAIL says little if drift turns out rarer than in the census, or if decay only halves it.

### Reported without a verdict

The fall of every pair; drift in each family; the family at every saved epoch in both arms, epoch 300 included, to show what the restart itself
does; the norm of the weights; the old rule of ADR-0033.

### Limits

One architecture and one task. The restart with an empty optimizer state is not how the census was trained; it is the same in both arms, but
drift may be more or less common than in an uninterrupted run. Families are chosen, not sampled: the share of models that drift here is not an
estimate for new models. A GPU sums in an order that is not fixed, and no arm is run twice.

## What would change this ADR

Nothing after the run. A correction is a new dated ADR that supersedes this one.

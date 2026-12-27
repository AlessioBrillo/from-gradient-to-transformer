---
adr: 0056
title: Ask whether the initial weights or the training data decide which circuit copies
date: 2026-12-28
status: ACCEPTED
phase: 7
tags: [type/ledger, phase/7]
---

## Context

The census of ADR-0052 found two families among thirty models that all copy: in 22 the copy needs the value input of layer 2, in 8 it
does not. A seed there set both the initial weights and the data, so the census cannot say which of the two decides.

**Exploration, declared.** On the saved weights of the census, with 128 sequences, accuracy with layer 1 kept in query and key
but not in value was already at most 0.03 or at least 0.99 at epoch 250, and every model ended in the family it had then. One
model (seed 121) left its family at epoch 500 and came back. So the family can be read at epoch 250, twelve times earlier. Those
models are not used here.

## Decision

### Models

Twelve initial weights (seeds 200 to 211, `build` as in ADR-0052) crossed with ten streams of training data (generator seeds
300 to 309): **120 models**, one per pair. The ten streams are independent; the twelve models of a stream see the same batches in
the same order. Everything else is ADR-0052: architecture, task, optimizer, clipping and a cosine schedule over 3000 epochs. Training
**stops at epoch 250** of that schedule. Weights are saved at epochs 50, 100, 150 and 250.

A speed probe runs first and reads speed only. If the run is projected to exceed 8 hours it does not start.

### Measure

On 1024 sequences (data seed 1056) and their copy queries: accuracy with layer 1's output kept in Q and K, and replaced by its batch mean
in V and in the direct path. A model is **value-free** if that accuracy is at least 0.5. A model **copies** if its intact accuracy is
at least 0.95; only these enter the verdicts.

### Instrument gate

The gate of ADR-0052 (split forward pass within 1e-4 on every model, the six known labels). In addition at least 114 of the 120
models copy, at most 6 of those that copy lie between 0.1 and 0.9, and the share of value-free models is between 5% and 95%. Otherwise no verdict is
reported: with a blurred family, or only one family, the question cannot be answered here.

### Verdicts

The statistic is the variance of the share of value-free models over the twelve rows (initial weights), and over the ten columns (data). Its
null distribution comes from 10000 random permutations of the outcomes over the cells (generator seed 0).

1. **The initial weights matter:** PASS if the permutation p-value of the rows is below 0.025.
2. **The data matters:** PASS if that of the columns is below 0.025.

Both can pass, and both can fail. Both failing would mean that neither has a detectable effect of its own: the family
would depend on the pair, or on something else.

**How often this passes if I am right.** Simulated with a latent normal model and a value-free share of 27%, 150 repetitions
with 300 permutations each:

| Share of the latent variation due to the weights | Due to the data | Verdict 1 passes | Verdict 2 passes |
|---|---|---|---|
| 0 | 0 | 0.03 | 0.02 |
| 0.3 | 0 | 0.69 | 0.00 |
| 0.5 | 0 | 0.93 | 0.00 |
| 0.8 | 0 | 0.99 | 0.00 |
| 0 | 0.5 | 0.00 | 0.95 |
| 0.4 | 0.4 | 0.75 | 0.83 |

A FAIL is therefore weak evidence against an effect below about a third of the variation.

### Reported without a verdict

The grid of the 120 families; the share of the variance of the outcomes explained by rows and by columns, with a 95% interval from
resampling rows and columns; the family at epochs 50, 100 and 150 among the models that already copy.

### Limits

One architecture, one task, one configuration. Family at epoch 250, not at the end: that it stays rests on the thirty models of the
census. "Data" means the whole stream, not which part of it matters. A GPU sums in an order that is not fixed, so a cell trained twice
need not give the same weights; the run does not measure how often it would give the other family.

## What would change this ADR

Nothing after the run. A correction is a new dated ADR that supersedes this one.

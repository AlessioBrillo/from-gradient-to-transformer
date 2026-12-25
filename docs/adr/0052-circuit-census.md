---
adr: 0052
title: Count how often each circuit carries the content-based copy
date: 2026-12-24
status: ACCEPTED
phase: 7
tags: [type/ledger, phase/7]
---

## Context

ADR-0051 found that models which copy equally well do it through different circuits. That rests on six
models, so nothing can be said about how common each circuit is, or how often a rule written for one
mechanism misses the others. ADR-0051 also failed because it listed the mechanisms in advance. This
ADR trains many more models and labels them without a list. It is committed before the code exists.

**Exploration, declared.** The label below was tried on the six known models (512 sequences, data seed
1051). It was unique on all of them: four `KV` (the relay), one `Q` (the pointer), one `K`. The old rule
confirmed one of the six, the pointer. Those models are not part of the census.

## Decision

### Models

The configuration of ADR-0033 at its standard scale: two attention-only layers, four heads, width 64,
vocabulary 256, length 64, 3000 epochs of 128 steps, batch 64, AdamW at 1e-3 with weight decay 0.1, one
cosine schedule over the run, gradient norm clipped to 1 per model. Model seeds from **100** upward: a seed
sets the initial weights with `build_seeded_model`.

Two things differ from ADR-0033, for speed only:

- models are trained together, each with its own data, gradients, clipping and optimizer state. A test
  requires the same weights as one-by-one training on the same batches;
- sequences come from a vectorised generator of the same distribution, not the same random stream. A test
  compares its structure and its distances with the original.

**How many.** A speed probe runs first and looks at speed only. If 60 models are projected to fit in 8 hours
of one GPU session the census has **60** (seeds 100 to 159), otherwise **30** (100 to 129). If 30 do not fit in
two sessions, the run does not start and the design is reconsidered.

### Label

On 1024 sequences (data seed 1052) and their copy queries, layer 1's attention output is replaced by its batch
mean, position by position, everywhere except in a set of inputs of layer 2. All eight subsets of query, key
and value are measured, with the direct path to the logits always replaced. The label is the **smallest subset
with accuracy of at least 0.9**. Two smallest subsets of the same size give `ambiguous`; none gives `none`.

A model **copies** if its intact accuracy on those queries is at least 0.95. Only these enter the verdicts; the
others are counted and reported.

### Instrument gate

The split forward pass equals the model's own logits to 1e-4 on every model, and the label of each of the six
known models is the one stated above. Otherwise no verdict is reported.

### Verdicts

Shares are over the models that copy; intervals are Wilson 95%.

1. **The label works:** PASS if at least 90% of them get a single label (neither `ambiguous` nor `none`).
2. **No single circuit:** PASS if the upper bound of the share of the most common label is below 0.9.
3. **A one-mechanism rule misses most:** PASS if the upper bound of the share of models with a head confirmed by
   the rule of ADR-0033 (content mass at least 0.30 and its composition score at least 0.40) is below 0.5.

These rules were worked on the exploratory shares before the run. If the most common circuit has a true
share of 2/3, verdict 2 passes with probability 0.92 at 30 models and 0.997 at 60; at a true share of 0.95 it
passes less than once in a thousand. A first draft asked the *second* most common circuit to exceed 10%,
which would have failed four times out of five at 30 models for lack of data. It was dropped here.

### Reported without a verdict

The share of every label with its interval; the same labels with another sequence's activation in place of
the mean (resample ablation); the labels at epochs 250, 500, 1000 and 2000, to see whether a model changes
circuit while it trains; the epoch at which copying appears.

### Limits

One architecture, one task, one set of hyperparameters: these are shares for this setting, not for
transformers. Whole-layer ablation, not single heads. All models of one run draw data from one random
generator, so they are independent samples but the run is repeated as a whole. A label names the inputs that
are sufficient, not everything a model does.

## What would change this ADR

Nothing after the run. A correction is a new dated ADR that supersedes this one.

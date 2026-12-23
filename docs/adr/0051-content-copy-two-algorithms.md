---
adr: 0051
title: Ask which input of the second layer carries the content-based copy
date: 2026-12-23
status: ACCEPTED, run pending
phase: 7
tags: [type/ledger, phase/7]
---

## Context

On the variable-distance task (ADR-0033) the model copies by content on every seed, yet the per-head
rule confirms no head, and on two seeds the attention mass on the token after the previous occurrence
is only about 0.1. What the circuit computes was an open question. The rule looks for one mechanism:
an earlier head composing with the **key** of a later one.

**Exploration, declared.** The three checkpoints trained before the seeding fix
(`results/remote/induction-content`) were used to develop this test. They showed two algorithms:

- **pointer:** a first-layer head finds the previous occurrence and the second layer's **query** uses
  it to read the next position. The first layer's output is needed in the query only;
- **relay:** the first layer writes what surrounds each key token into later positions, and the
  second layer matches (**key**) and reads (**value**) that copy. It is needed in both, not in the query.

The checkpoints of the published run (`results/remote/induction-content-v2`) have **not** been
examined with this test. This ADR is committed before the measurement code exists.

## Decision

### Measure

For each seed of the published run: 1024 variable-distance sequences (data seed 1051), accuracy on the
copy queries. The first layer's attention output is replaced by its mean over the batch, position by
position, in a chosen set of the four places the second layer uses it: its query, key and value inputs
and the direct path to the logits.

- `keep_X`: replaced everywhere except in X;
- `drop_X`: replaced in X only.

### Instrument gate

With nothing replaced, the split forward pass must equal the model's own logits to 1e-4 and its copy
accuracy must match the manifest's to within 0.01. Otherwise no verdict is reported.

### Labels

- **pointer** if `keep_Q` ≥ 0.9 and `drop_Q` ≤ 0.5;
- **relay** if `keep_KV` ≥ 0.9, `drop_K` ≤ 0.5 and `drop_V` ≤ 0.5;
- **neither** if none or both of these hold.

### Verdicts

1. **Two-channel account:** PASS if every seed is a pointer or a relay.
2. **Prediction:** PASS if seed 2 is a pointer and seeds 0 and 1 are relays. This is read off the
   published content mass alone (0.86 on seed 2, 0.11 and 0.07 on seeds 0 and 1).

### Limits

Mean ablation of a whole layer's output, not of single heads; two-layer attention-only models on one
synthetic task; six models in all, so how often each algorithm appears is not estimated. The verdicts
of ADR-0033 do not change.

## What would change this ADR

Nothing after the run. A correction is a new dated ADR that supersedes this one.

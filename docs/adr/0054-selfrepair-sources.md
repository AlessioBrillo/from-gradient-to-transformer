---
adr: 0054
title: Ask which later components hide the name movers' direct effect
date: 2026-12-24
status: ACCEPTED
phase: 7
tags: [type/ledger, phase/7]
---

## Context

ADR-0048 found that 86% of the name movers' direct effect does not show in the whole network. The pages say "later
heads compensate". That run did not measure where the difference comes from: later attention heads, later MLPs,
or the scale of the final LayerNorm, which grows or shrinks every contribution at once. Rushing and Nanda (2024)
report that the LayerNorm alone can repair up to about 30% of a direct effect. ADR-0042 followed the later heads for L9H6
only, one edge at a time, with a remainder.

## Decision

### Measure

Prompts, corruption, metric (LD, the logit difference) and patching as in ADR-0048, on seeds **6, 7 and 8**, not used
before. One sender head is patched and the network runs on. At the last position the residual stream is a sum, so
the change of LD splits with no remainder:

`total = D + H + M + S`

- `D`: the sender's own change, read with the clean LayerNorm scale;
- `H`: the changes of all later attention heads, read the same way;
- `M`: the changes of all later MLPs, the one in the sender's layer included, read the same way;
- `S`: the change of the LayerNorm scale, applied to the whole patched stream.

For a group of senders, the part of the direct effect hidden by X is `c_X = −Σ sign(D)·X / Σ |D|`, and
`c = c_H + c_M + c_S`. ADR-0048 recomputed the LayerNorm inside its direct effect, so `c` is close to its 0.86 but
is not the same quantity.

### Instrument gate

The parity gate of stage 1, and `|total − (D + H + M + S)|` at most 1e-3 for every sender and batch. Otherwise no
verdict.

### Verdict

**PASS** if, for the three name movers, `c ≥ 0.5` and `c_H ≥ c / 2`, on the pooled seeds and on each seed alone.

A PASS supports the sentence "later heads compensate". A FAIL with `c ≥ 0.5` means that the sentence names the wrong
source and has to be rewritten on every page.

### Reported without a verdict

`c_H`, `c_M` and `c_S` for each name mover. The same for 12 unnamed heads of layers 9 and 10 with the **largest**
`|D|` on seed 0: the controls of ADR-0048 were drawn at random and had direct effects close to zero, so their share was a
ratio of small numbers.

### Limits

One model, one task, one corruption. The split says where the change appears, not why: a later head may react to
the sender or to another later head.

## What would change this ADR

Nothing after the run. A correction is a new dated ADR that supersedes this one.

---
adr: 0046
title: Ask whether the name movers' direct effect is compensated downstream (self-repair)
date: 2026-12-19
status: ACCEPTED
phase: 7
tags: [type/ledger, phase/7]
---

## Context

ADR-0035 found that ablating the three name movers of GPT-2 small changes the indirect-object
behaviour no more than random triples do, while their direct path to the logits is large
(stage 8). ADR-0042 traced this for one head, L9H6. The literature has a general account of such
a gap, self-repair (McGrath et al. 2023): later components change their output when an earlier
one is removed, so the full-network effect is smaller than the direct one. The ADR-0035
pre-registration did not model it. This ADR asks whether it holds for the three name movers as a
group, against heads that are not named. It is committed before the code is extended.

## Decision

### Fixed configuration

Model, data, metric and corruption as ADR-0040 and ADR-0042 (the repository's `GPT2`, IOI prompts
of seeds 0, 1, 2, ABC corruption, `LD = logit[IO] − logit[S]`). For a head, **total** is the
effect of replacing its output by the corrupted one and re-running the network; **direct** is the
effect of its output change on the logits through the final LayerNorm only. Both are as in
ADR-0042 (`path_effects`); the indirect paths are not computed here.

- **Name movers:** L9H6, L9H9, L10H0.
- **Control heads:** 12 heads drawn with `numpy.random.default_rng(0)` from layers 9 and 10,
  excluding the three name movers and the named receivers of ADR-0042.

### Statistic

For a group, with means over the three seeds,
`f = Σ (direct − total) / Σ |direct|`, summed over the heads of the group. f is the share of the
direct effect that the full network does not show; f > 0 means compensation.

### Verdict

**PASS** if `f(name movers) ≥ 0.5` **and** `f(name movers) − f(controls) ≥ 0.25`. Otherwise
**FAIL**.

The reading, fixed now: a PASS says that, on this task, the name movers' direct effect is mostly
not visible in the full-network effect and the controls do not behave that way, which is what
self-repair predicts. A FAIL says the group-level gap is not larger than for unnamed heads and
the ADR-0035 result is not explained by compensation in this form.

### Limits

The two induction heads of ADR-0035 are **not** included: their effect on the indirect-object
metric is near zero, so a ratio of effects on that metric says nothing about them; their
ablation is measured on in-context loss, a different code path. One model, one task, one
corruption, and patching by corrupted output rather than mean ablation.

## What is reported

The manifest `results/gpt2_selfrepair.json`, a Ledger entry and the Rung 7 page.

## What would change this ADR

Nothing after the first run. A correction is a new dated ADR that supersedes this one.

---
adr: 0048
title: Repeat the self-repair test with the sign fixed, on seeds not yet used
date: 2026-12-22
status: ACCEPTED
phase: 7
tags: [type/ledger, phase/7]
---

## Context

ADR-0046 asked whether the direct effect of the three name movers (L9H6, L9H9, L10H0) is
compensated downstream. It failed as written: its statistic `f = Σ (direct − total) / Σ |direct|`
assumes a positive direct effect. Here the effect is "patched minus clean", and the name movers
write *towards* the right answer, so their direct effect is **negative** (−0.64, −1.87, −0.50).
For a negative direct effect, compensation means `total` is *less negative* than `direct`, and
`direct − total` is then negative: the statistic reports compensation as its opposite
(`f = −0.85`). The error is in the pre-registered formula, not in the run (Ledger, 2026-12-21).

Recomputing the corrected statistic on the three seeds of that manifest gives +0.85 for the name
movers and −0.57 for the controls. That number was **not** a verdict: the correct sign was chosen
after those seeds had been read. This ADR fixes the corrected statistic and tests it on seeds
that have not been seen.

## Decision

### Fixed configuration

Everything of ADR-0046 (model, IOI prompts, ABC corruption, `LD = logit[IO] − logit[S]`,
name movers, the 12 controls drawn with `default_rng(0)`, `path_effects` for total and direct)
except the seeds: **3, 4, 5**.

### Statistic

For a group of heads, with means over the three seeds,
`g = 1 − Σ sign(direct)·total / Σ |direct|`.
`g` is the share of the direct effect that the full network does not show, whatever its sign:
`g = 0` when total equals direct, `g > 0` when the total is smaller in the direction of the
direct effect, `g > 1` when it has the opposite sign.

### Verdict

**PASS** if `g(name movers) ≥ 0.5` **and** `g(name movers) − g(controls) ≥ 0.25` on the pooled
three seeds **and** both conditions also hold on each seed taken alone. Otherwise **FAIL**. The
two thresholds are those of ADR-0046, not re-tuned.

Reading, fixed now: a PASS says that on this task the name movers' direct effect is mostly not
visible in the full-network effect and unnamed heads do not behave that way, which is what
self-repair predicts, replicated on unseen prompts. A FAIL says the first measurement does not
replicate.

### Limits

The controls have small direct effects, so `g(controls)` is a ratio of small numbers and is
read only through the margin rule. The test shows compensation, not its source; the
head-by-head account is ADR-0042's. One model, one task, one corruption.

## What is reported

`results/gpt2_selfrepair_adr0048.json`, a Ledger entry, the Rung 7 page and the status table.
ADR-0046's manifest and its FAIL stand unchanged.

## What would change this ADR

Nothing after the run. A correction is a new dated ADR that supersedes this one.

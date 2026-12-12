---
adr: 0042
title: Rung 6, why L9H6 is a name mover by direct path and not by full patching
date: 2026-12-12
status: ACCEPTED
phase: 7
tags: [type/ledger, phase/7]
---

## Context

Two recorded measures disagree on the same head of GPT-2 small on the IOI task. ADR-0035 stage 8
ranks L9H6 second of 144 by its **direct** path to the logits (patching it lowers the logit
difference). ADR-0040 finds that patching the same head's output and re-running the whole network
**raises** the logit difference, so it ranks 142nd by fall. The Rung 6 page says the run does not
explain the difference.

Wang et al. 2022 describe two groups downstream of the name movers: negative name movers (L10H7,
L11H10), which write against the indirect object, and backup name movers, which take over when a
name mover is disturbed. Either could make the full-network effect differ from the direct one. This
ADR asks whether they do, and is committed before the experiment module exists.

## Decision

### Fixed configuration

- Model, data, metric and corruption as ADR-0040: `openai-community/gpt2` in the repository's own
  `GPT2`, IOI prompts of seeds 0, 1, 2, ABC corruption, `LD = logit[IO] − logit[S]` at the last
  position. All effects are `LD(intervened) − LD(clean)` in logit units.
- Sender: **L9H6**. L9H9 and L10H0 are measured the same way, for comparison only.
- Receivers: every head in a layer after the sender's (for L9H6, the 24 heads of layers 10 and 11).

### The measures, per sender and per seed

Let `δ = (z_corrupt − z_clean) W_O` be the change of the sender's contribution to the residual
stream, at every position.

- **Total effect:** the sender's output replaced by the corrupted one and the whole network re-run
  (ADR-0040's ground truth).
- **Direct effect:** `δ` at the last position added to the clean final residual stream, then the
  final LayerNorm and unembedding (ADR-0035 stage 8).
- **Indirect effect through receiver h:** `δ` added to the clean residual stream entering h's
  layer, h's output recomputed, and the change of h's output taken through h's direct path to the
  logits. MLPs and other heads are not re-run: this is the single edge sender → h → logits.
- **Remainder:** `total − direct − Σ over all receivers` (MLP paths, longer paths, the final
  LayerNorm's non-linearity).

### Verdict

The **named set** is the negative name movers L10H7 and L11H10 and Wang et al.'s backup name movers
in layers 10 and 11: L10H1, L10H2, L10H6, L10H10, L11H2, L11H9. (Their backup set also has L9H0 and
L9H7, which sit in the sender's layer and cannot read from it.)

With `S` = the sum of the indirect effects through the named set and `R` = total − direct, both as
means over the three seeds, for sender L9H6:

**PASS** if `S` has the same sign as `R` **and** `|S| ≥ 0.5 |R|`. Otherwise **FAIL**.

Reported without a criterion: the five receivers with the largest indirect effect by magnitude, the
sum over all receivers, the remainder, and the same quantities for L9H9 and L10H0.

### What a result does and does not say

- One model, one task, one corruption. Single-edge effects do not add exactly, so the remainder is
  reported rather than assumed small.
- A PASS says the known downstream heads carry most of the difference on this task, not that the
  mechanism of any of them is established.
- A FAIL says the difference goes elsewhere (other heads, MLPs or longer paths); it is reported,
  and the threshold is not moved.

## What is reported

The manifest `results/gpt2_l9h6_paths.json` (from a clean clone, `git_dirty: false`), a Ledger
entry, the Rung 6 section of `portfolio/RESULTS.md` and `portfolio/projects/rung-6-atp/index.md`.

## What would change this ADR

Nothing after the first run. A correction is a new dated ADR that supersedes this one.

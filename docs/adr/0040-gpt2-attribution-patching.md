---
adr: 0040
title: Rung 6, attribution patching on GPT-2 small, checked against activation patching
date: 2026-12-11
status: ACCEPTED
phase: 7
tags: [type/ledger, phase/7]
---

## Context

Rung 6 of the ladder, automated circuit discovery, was descoped on 2026-08-01 because its
placeholder simulated the comparison with random draws. ADR-0035 then measured, on GPT-2 small
and the IOI task, the direct path of every head by patching it one at a time. That method costs
one forward pass per head; automated discovery needs something that scores every head at once.

Attribution patching (AtP; Nanda 2023, Kramár et al. 2024) is the first-order approximation of
activation patching. For a head with output `z` (its attention-weighted values before the
output projection) it estimates the effect of patching `z` from the clean to the corrupted run
as `(z_corrupt − z_clean) · ∂LD/∂z`, evaluated on the clean run. Two forward passes and one
backward pass score all 144 heads.

This ADR asks one question: **on this model and this task, does AtP rank the heads the way
activation patching does?** It is committed before the experiment module exists.

## Decision

### Fixed configuration

- Model and data as ADR-0035 stage 8: `openai-community/gpt2` in the repository's own `GPT2`
  (parity with Hugging Face is ADR-0034 stage 1, re-checked by the run), the IOI prompts of
  `ioi_groups` with evaluation seeds 0, 1, 2 (100 prompts each), and the ABC corruption of
  `abc_corrupt` (the final-clause S replaced by a third name, generator seeded by the seed).
- Metric `LD`: the mean over prompts of `logit[IO] − logit[S]` at the last position.
- A head's output is patched **at every position**, and the whole network downstream is re-run
  (this is not the one-hop direct path of ADR-0035).

### The two measures, per head and per seed

- **Ground truth:** `Δ_h = LD(clean with z_h from the corrupted run) − LD(clean)`, one patched
  forward pass per head per template group.
- **AtP estimate:** `Â_h = Σ_{positions, d_head} (z_corrupt − z_clean) · ∂LD/∂z`, from one
  backward pass on the clean run.

A head's **fall** is `−Δ_h` (or `−Â_h`): how much patching it lowers the logit difference.

### Verdict

**PASS** if both hold:

- (a) the Spearman rank correlation between `Â` and `Δ` over the 144 heads, averaged over the
  three seeds, is at least **0.6**;
- (b) at least **2** of the three name movers L9H6, L9H9, L10H0 (Wang et al. 2022, as in
  ADR-0034/0035) are in the top 10 heads by AtP fall, averaged over seeds as the mean count.

Otherwise **FAIL**.

Reported without a criterion: the top-10 overlap between AtP and patching; the name movers'
ranks under patching; the number of sign disagreements among the 20 heads with the largest
`|Δ|`; the wall-clock ratio of AtP to patching.

### What a result does and does not say

- One model, one task, one corruption. AtP is a linear approximation; known failure modes
  (attention saturation, cancelling paths) are why (a) is a correlation, not equality.
- This is **not ACDC**: no edges, no iterative pruning, no threshold sweep. A PASS says AtP is a
  usable cheap screen on this task, not that it discovers a full circuit. ACDC stays descoped.
- A FAIL on (b) with a PASS on (a) would say the name movers are not what patching ranks first
  for the full path under ABC; that is reported, not explained away.

## What is reported

The manifest `results/gpt2_atp.json` (from a clean clone, `git_dirty: false`), a Ledger entry,
the Rung 6 section of `portfolio/RESULTS.md` and `portfolio/projects/rung-6-atp/index.md`.

## What would change this ADR

Nothing after the first run. A correction is a new dated ADR that supersedes this one.

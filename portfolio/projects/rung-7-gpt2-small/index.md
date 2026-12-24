---
description: "Hand-written hooks, detector, ablation and path patching on a pretrained model, criteria fixed first"
tags: [gpt2, induction-heads, ioi, pre-registration, mechanistic-interpretability]
phase: 7
rung: 7
---

# Rung 7: the same instruments on GPT-2 small

**Question.** Do instruments built on toy models work on a real pretrained one, where the literature says
what to expect?

**Answer.** They work, and they show why removing a head is a poor test of whether it matters. Every
rule was fixed before the code ([ADR-0034](../../../docs/adr/0034-gpt2-small-real-model-test.md),
[ADR-0035](../../../docs/adr/0035-gpt2-mean-ablation-and-direct-path-patching.md)); three seeds.

| Stage | Rule | Measured | Verdict |
|---|---|---|---|
| 1 Parity with Hugging Face | error at most 1e-5 | about 1e-6 | PASS |
| 2 Known induction heads found by attention | both in the top 10 of 144 | ranks 1 and 2 | PASS |
| 3 Removing those two hurts (zero) | gain falls at least 10% | no fall | **FAIL** |
| 4 The model solves the name task | logit difference at least 2 | 2.754 ± 0.113 | PASS |
| 5 Removing the three name movers hurts (zero) | falls at least 30% | 0.017 ± 0.019 | **FAIL** |
| 6 As 3, with mean ablation | at least 10% | 0.008 ± 0.000 | **FAIL** |
| 7 As 5, with mean ablation | at least 30% | 0.128 ± 0.013 | **FAIL** |
| 8 Name movers have the largest direct effects | each in the top 10 | ranks 1, 2 and 3 | PASS |

<!-- manifest: results/gpt2_small_stage1.json -->
<!-- manifest: results/gpt2_small_stage2.json -->
<!-- manifest: results/gpt2_small_stage3.json -->
<!-- manifest: results/gpt2_small_stage4.json -->
<!-- manifest: results/gpt2_small_stage5.json -->
<!-- manifest: results/gpt2_small_stage6.json -->
<!-- manifest: results/gpt2_small_stage7.json -->
<!-- manifest: results/gpt2_small_stage8.json -->

## Reading the four failures

**The 30% rule was a mistake in the pre-registration, not a failed replication.** Wang et al. (2023,
section 3.4) knock out all the name movers and report only a 5% drop, because backup heads take over. A
small fall is what the source describes. This page said "did not reproduce" until 2026-12-23. The
verdicts stay FAIL: a threshold is not moved after the run.

The induction heads are redundant in the same way: at least five heads attend to the copy position almost
as strongly, and removing the top ten takes away 77% of the gain. That comparison had no rule.

**Changing the method did not help.** The easy excuse for stages 3 and 5 was zero ablation, which pushes a head outside its
usual range. Stages 6 and 7 asked again with mean ablation, under rules fixed first, and failed too. For the name movers the
fall was smaller than random triples of heads reach at their 95th percentile (22.1%).

**One run was thrown away for its provenance.** It had been made in a container without a checkout, so its record said
`git_dirty: true`. Editing that field would have left the numbers right and the evidence false. The run was repeated from a
clean clone and agreed to every digit shown.

## Is the work really taken over?

Yes. [ADR-0048](../../../docs/adr/0048-selfrepair-corrected-statistic.md) compares each head's direct effect
with what the whole network shows (**PASS**): 86% of the name movers' direct effect is hidden downstream.
Twelve unnamed heads do not behave that way.

<!-- manifest: results/gpt2_selfrepair_adr0048.json -->

By what? [ADR-0054](../../../docs/adr/0054-selfrepair-sources.md) splits the difference with no remainder, on new seeds
(**PASS**). Share of the direct effect that each source hides; a negative share adds to it instead:

| Head | Later attention heads | Later MLPs | LayerNorm scale | All |
|---|---|---|---|---|
| The three together | 0.88 | -0.03 | 0.02 | 0.87 |
| L9H6 | 1.42 | 0.02 | 0.01 | 1.45 |
| L9H9 | 0.82 | -0.05 | 0.02 | 0.79 |
| L10H0 | 0.39 | -0.00 | 0.02 | 0.41 |

<!-- manifest: results/gpt2_repair_sources.json -->

So it is attention heads that compensate. Rushing and Nanda (2024) report up to about 30% from the LayerNorm alone, averaged
over other heads and text; on this task it is about 2%.

A first attempt, [ADR-0046](../../../docs/adr/0046-gpt2-name-mover-self-repair.md), **failed** because its
statistic had the wrong sign for a negative effect
<!-- manifest: results/gpt2_selfrepair.json -->. The fix was fixed in writing first and measured
on seeds the first run never used. [Rung 6](../rung-6-atp/index.md) shows where the compensation goes.

## Limits

One model and one task. Stage 8 is one-hop path patching, not the full indirect-object circuit, which this
repository does not claim. Browse the heads in the
[explorer](https://alessiobrillo.github.io/from-gradient-to-transformer/explorer/index.html).

**Reproduce:** `make reproduce-gpt2` (about 15 minutes on CPU), `make reproduce-gpt2-adr0035` (about 55),
`make reproduce-selfrepair` (about 10).

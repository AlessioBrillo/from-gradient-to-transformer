---
title: "Rung 6: Attribution patching on GPT-2 small"
description: "A first-order estimate of every head's causal effect, checked against exact activation patching, with the criteria frozen first"
tags: [gpt2, attribution-patching, ioi, pre-registration, mechanistic-interpretability]
phase: 7
rung: 6
---

**Problem**: finding which heads matter for a behaviour by patching them one at a time costs one forward pass per head. Attribution patching (AtP) estimates all of them from one backward pass. Does that estimate rank the heads of GPT-2 small the way the exact measurement does?

**Methodology**:
- The task and corruption of ADR-0035 stage 8: indirect-object prompts, with the final-clause subject replaced by a third name (the ABC corruption), three seeds of 100 prompts.
- Exact measure: patch one head's output (at every position) from the corrupted run into the clean run and re-run the network, for each of the 144 heads.
- Estimate: `(z_corrupt - z_clean) . dLD/dz` per head, from two forward passes and one backward pass (`src/experiments/exp10_gpt2_atp.py`, hooks on `c_proj`, no change to the model).
- Criteria frozen in [ADR-0040](../../../docs/adr/0040-gpt2-attribution-patching.md) before the module existed: PASS if the mean Spearman correlation is at least 0.6 **and** at least two of the three name movers are in AtP's top 10.

**Key Result**:
<!-- manifest: results/gpt2_atp.json -->
**ADR-0040 PASS.** The rank correlation between the estimate and exact patching over the 144 heads is 0.964 ± 0.009 (three seeds), and nine to ten of the ten heads with the largest fall are the same under both. Two of the three name movers are in AtP's top 10 (L9H9 at rank 4, L10H0 at rank 6 or 7); L9H6 is not, and it is at rank 142 of 144 under exact patching too, so the two measures agree on it. The estimate took about 12 seconds per seed against about 543 seconds for the exact patching, 2.3% of the cost, on CPU.

<!-- manifest: results/gpt2_atp_heads.json -->
Patching L9H6 *raises* the logit difference (0.27 exactly, 0.23 estimated), while L9H9 and L10H0 lower it (0.41, 0.31):

![Attribution estimate against exact patching, one point per head](../../figures/exp10_gpt2_atp.png)

*Attribution patching against exact patching on GPT-2 small: one point per attention head.*

## Why L9H6 is a name mover by direct path only (ADR-0042)

Patching L9H6 from the corrupted run can be followed three ways: the whole network, straight to the logits, and through one later head at a time. The question, fixed in [ADR-0042](../../../docs/adr/0042-gpt2-l9h6-direct-vs-indirect.md) before the code existed, was whether Wang et al.'s negative and backup name movers carry at least half of the difference between the first two.

<!-- manifest: results/gpt2_l9h6_paths.json -->
**PASS.** The direct path alone lowers the logit difference by 0.642 ± 0.019, the whole network raises it by 0.267 ± 0.021, and the eight named receivers account for 0.928 ± 0.040 of the 0.909 between them. The largest single receivers are L10H7, a negative name mover (0.37), L10H0, a name mover (0.23), and L11H10, the other negative name mover (0.18). Summed over all 24 later heads the single edges give 1.216, more than the gap, and the remaining paths (MLPs, longer paths, the final LayerNorm) push back by 0.307.

So L9H6 does write the name, and the heads that read it undo more than what it wrote. That is why the two measures disagree. L9H9 shows the same compensation (direct -1.874, through the named receivers +1.725) but not enough to change its sign.

![The effect of patching each name mover: direct path, through the named receivers, whole network](../../figures/exp11_gpt2_l9h6.png)

*The L9H6 effect through the direct path, through the named receivers, and through the whole network (ADR-0042).*

This is one edge at a time on one task and one corruption: single-edge effects do not add exactly, and the result says where the difference goes, not how those heads compute it.

**Reproduce**: `make reproduce-gpt2-atp` (about 30 minutes on CPU after a one-time weight download), and `make reproduce-gpt2-l9h6` (about 5 minutes).

**Limitations**:
- One model, one task, one corruption. AtP is linear: it agrees here, and this says nothing about tasks where attention saturates or paths cancel.
- This is **not ACDC**: there are no edges, no iterative pruning and no threshold sweep. It shows AtP is a usable cheap screen of heads on this task, not that it recovers a circuit.
- L9H6 sits at the bottom here although ADR-0035 ranks it second by direct effect. The follow-up below explains the difference for this task.

**Links**: [RESULTS](../../RESULTS.md), [Honesty Ledger](../../LEDGER.md), [Rung 7](../rung-7-gpt2-small/index.md), [capstone MOC](../../../07_capstone/_MOC.md).

## Rung 6 — Attribution patching on GPT-2 small (pre-registered, ADR-0040; PASS)

<!-- manifest: results/gpt2_atp.json -->

**Question**: does the first-order estimate `(z_corrupt - z_clean) . dLD/dz` rank the 144 heads of
GPT-2 small the way exact activation patching does, on the indirect-object task with the ABC
corruption? Criteria frozen in [ADR-0040](../../../docs/adr/0040-gpt2-attribution-patching.md); three
seeds of 100 prompts.

| Measure | Value over three seeds | Criterion |
|---|---|---|
| Spearman correlation, estimate against exact patching, 144 heads | 0.964 ± 0.009 | at least 0.6 |
| Name movers in the estimate's top 10 (of L9H6, L9H9, L10H0) | 2 | at least 2 |
| Heads shared by the two top-10 lists | 9.3 of 10 | reported only |
| Sign disagreements among the 20 largest effects | 0.7 of 20 | reported only |
| Time, estimate against exact patching | 11.5 s against 543 s (ratio 0.023) | reported only |

**The third name mover pushes the other way here** (second run with `--heads`, same verdict and
metrics, both values of all 144 heads): patching L9H6 *raises* the logit difference, by 0.27 exactly
and 0.23 estimated, while patching L9H9 and L10H0 lowers it by 0.41 and 0.31. That is why L9H6 ranks
142nd by fall.

<!-- manifest: results/gpt2_atp_heads.json -->

![Attribution estimate against exact patching, one point per head](../../figures/exp10_gpt2_atp.png)

**Verdict PASS** (ADR-0040): both criteria hold. L9H9 is at rank 4 under the estimate and 6 under
exact patching, L10H0 at about 6.7 and 8.3; L9H6 is at rank 142 of 144 under both, so the one name
mover the estimate misses is one exact patching also puts last.

**Limits**: one model, one task, one corruption; a linear estimate that agrees here is not shown to
agree where attention saturates. This is not ACDC (no edges, no pruning).

## Rung 6, follow-up — why L9H6 has two ranks (ADR-0042)

Why L9H6 is second by direct effect in [Rung 7](../rung-7-gpt2-small/index.md) and last here:
pre-registered, **PASS**. The direct path of L9H6 alone lowers the logit difference by
0.642, the whole network raises it by 0.267, and the negative and backup name movers of Wang et al.,
taken one edge at a time, account for 0.928 of the 0.909 between them (L10H7 0.37, L10H0 0.23,
L11H10 0.18). Over all 24 later heads the edges sum to 1.216 and the remaining paths push back by
0.307. One edge at a time, one task, one corruption.

<!-- manifest: results/gpt2_l9h6_paths.json -->

**Reproduce**: `make reproduce-gpt2-atp`, `make reproduce-gpt2-l9h6`. Page: [Rung 6](../../projects/rung-6-atp/index.md).

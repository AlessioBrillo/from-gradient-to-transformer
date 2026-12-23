---
description: "A one-pass estimate of every head's causal effect, checked against exact activation patching"
tags: [gpt2, attribution-patching, ioi, pre-registration, mechanistic-interpretability]
phase: 7
rung: 6
---

# Rung 6: attribution patching on GPT-2 small

**Question.** Patching heads one at a time costs one forward pass per head. Attribution patching estimates
all of them from one backward pass, as `(z_corrupt − z_clean) · dLD/dz`. Does the estimate rank the 144
heads of GPT-2 small like the exact measurement?

**Answer: yes, on this task** (indirect objects, three seeds of 100 prompts; rule fixed first in
[ADR-0040](../../../docs/adr/0040-gpt2-attribution-patching.md); **PASS**).

| Measure | Value | Rule |
|---|---|---|
| Rank correlation with exact patching | 0.964 ± 0.009 | at least 0.6 |
| Name movers in the estimate's top 10 | 2 of 3 | at least 2 |
| Heads shared by the two top-10 lists | 9.3 of 10 | none |
| Seconds, estimate and exact | 11.5, 543 | none |

<!-- manifest: results/gpt2_atp.json -->
<!-- manifest: results/gpt2_atp_heads.json -->

![Attribution estimate against exact patching, one point per head](../../figures/exp10_gpt2_atp.png)

## Why one name mover ranks near the bottom

L9H6 writes the right name, yet both measures put it at rank 142 of 144: patching it *raises* the
logit difference. [ADR-0042](../../../docs/adr/0042-gpt2-l9h6-direct-vs-indirect.md) followed its output
along separate paths (**PASS**). Straight to the logits it does its job, an effect of 0.642. Later heads
that read it, the negative and backup name movers of Wang et al. (2023), undo 0.928, more than it wrote.

<!-- manifest: results/gpt2_l9h6_paths.json -->

![Effect of each name mover: direct, through named receivers, whole network](../../figures/exp11_gpt2_l9h6.png)

So "how much does this head matter?" has two answers with opposite signs, and both are right. The general
version of the effect is measured in [Rung 7](../rung-7-gpt2-small/index.md).

## Limits

One model, one task, one corruption. The estimate is linear: agreeing here says nothing about places where
attention saturates. Single-edge effects do not add up exactly. This is not automated circuit discovery:
there are no edges and no pruning.

**Reproduce:** `make reproduce-gpt2-atp` (about 30 minutes on CPU) and `make reproduce-gpt2-l9h6` (about 5).

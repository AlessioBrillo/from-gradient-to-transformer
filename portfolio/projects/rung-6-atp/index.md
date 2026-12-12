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

**Reproduce**: `make reproduce-gpt2-atp` (about 30 minutes on CPU after a one-time weight download).

**Limitations**:
- One model, one task, one corruption. AtP is linear: it agrees here, and this says nothing about tasks where attention saturates or paths cancel.
- This is **not ACDC**: there are no edges, no iterative pruning and no threshold sweep. It shows AtP is a usable cheap screen of heads on this task, not that it recovers a circuit.
- L9H6, a reference name mover that stage 8 of ADR-0035 ranks second by direct effect, sits at the bottom here under both measures. The direct path of one hop and the full path of every downstream effect are different quantities; this run does not explain the difference.

**Links**: [RESULTS](../../RESULTS.md), [Honesty Ledger](../../LEDGER.md), [Rung 7](../rung-7-gpt2-small/index.md), [capstone MOC](../../../07_capstone/_MOC.md).

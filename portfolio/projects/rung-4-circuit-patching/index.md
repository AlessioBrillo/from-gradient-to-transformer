---
title: "Rung 4: Circuit Patching"
description: "Causal circuit discovery via activation patching and path patching in trained transformers"
tags: [circuit-patching, activation-patching, path-patching, mechanistic-interpretability]
phase: 1
rung: 4
---

**Problem**: Discover and verify computational circuits in trained transformers using causal intervention methods: activation patching (swap activations between runs) and path patching (isolate specific pathways).

**Methodology**:
- Train models on induction and modular addition tasks
- Detect induction heads via K-composition diagnostic
- Activation patching: hook the block's `attn` output directly (post-W_O, the tensor that survives to the next layer), swapping `resid_mid` from a corrupted run
- Path patching: isolate a single head's direct effect on logits via per-head W_O column blocks
- Head ablation: `head_mask` zeroes a head's contribution before W_O

**Key Result**:
<!-- manifest: results/exp4_circuit_patching.json -->
**The cascade on Rung 1's own standard-scale checkpoint** (`results/exp4_standard.json`, 3 seeds, re-measured 2026-11-17): head ablation costs 0.5895 ± 0.1405 of the logit difference and path patching attributes 0.7052 ± 0.0411 of it to the head directly; the head is a prefix-copying one, so this validates the *method*, not an induction circuit. Quick-mode 3-seed manifest: mean activation-patching recovery ~0.20 across 10 layer/position combos — a real, small, consistent circuit sensitivity. The "0/4 heads" figure this rung carried is **retracted** (2026-10-19): the detector measured the strict upper triangle of a causal softmax, which is identically zero, so it could never fire on any model. Head ablation and path patching had no target until Rung 1's detector was fixed; they now run on its confirmed head (above). Since 2026-10-19 the rung analyses Rung 1's own checkpoint (`--from-checkpoint`) instead of training a second model under the same claim.

**Figures**:
![Heatmap of attention patterns on the Rung 1 checkpoint](../../figures/exp4_attention_patterns.png) <!-- manifest: results/exp4_standard.json -->

*Attention patterns for the head analysed on Rung 1's own checkpoint.*

![Bar chart of head-ablation and path-patching effects on the logit difference](../../figures/exp4_patching_results.png) <!-- manifest: results/exp4_standard.json -->

*Head ablation and path patching on Rung 1's checkpoint: both interventions attribute the effect to the same head.*

**Reproduce**: `uv run python -m src.experiments.exp4_circuit_patching --quick` (smoke test) or `--quick --seeds 0,1,2` for the manifest config. For the cascade: `--from-checkpoint checkpoints/induction_standard --source-* ...`.

**Limitations**:
- The confirmed head is a prefix-copying head, not a content-based induction head, so the cascade validates the method, not an induction circuit
- The quick config is far below any threshold; cite only the standard-scale numbers above
- ACDC-style automated circuit discovery is descoped; attribution patching is [Rung 6](../rung-6-atp/index.md), on GPT-2 small rather than on this checkpoint

**Links**:
- [RESULTS](../../RESULTS.md) — per-rung numbers; [LEDGER](../../LEDGER.md) — the audits
- [research-plan](../../../07_capstone/research-plan.md) — where this rung sits in the experiment ladder
- [intervention-validity](../../../05_llm_engineering/proofs/intervention-validity.md) — my patch-site and metric fix reconstruction

**Next Steps**:
- Run on capstone model checkpoints (dense, so expect a negative)
- Extend to modular addition circuits (Fourier frequencies as circuits)

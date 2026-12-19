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

## Rung 4 — Circuit Verification via Activation and Path Patching

<!-- manifest: results/exp4_circuit_patching.json -->

**Question**: Can I find and causally validate a specific circuit via activation patching, path patching, and head ablation?

**Status**: [x] **The cascade ran end to end on Rung 1's own checkpoint (2026-10-20, re-measured 2026-11-17)** — and path patching is no longer unit-test-only. Patch site and metric fixed 2026-08-01 (see Honesty Ledger — the previous
implementation patched a tensor that never reached the residual stream, and measured
confidence rather than correctness). Path patching added; it did not exist in any form
before this pass. The pre-fix standard-scale recovery numbers (0.787, 0.270, ...) that
used to live in this section are **retracted** — they measured `top1 − top2` under a patch
that mostly didn't land, so they don't mean what they claimed to. Vocabulary-ambiguity task
design bug (see Rung 1) fixed 2026-08-02, since this rung reuses
`make_repeated_token_data`; `--seeds` added.

### The cascade, on the model Rung 1 trained (2026-10-20, re-measured 2026-11-17)

<!-- manifest: results/exp4_standard.json -->

Standard scale, the checkpoint of the full-budget run (epoch 3000), 3 seeds, analysed
with `--from-checkpoint` (the model is loaded, not retrained — the cascade is one
model, not two):

| Metric | Value (mean ± std, n=3) |
|--------|--------------------------|
| Confirmed heads (per seed) | 3, 3, 3 (all in the first layer) |
| **Head ablation effect** (drop in the answer−counterfactual logit difference) | **0.5895 ± 0.1405** (range 0.464–0.786) |
| **Path-patching effect** (the head's *direct* effect on the logits) | **0.7052 ± 0.0411** (range 0.648–0.742) |
| Mean activation-patching recovery (layer/position combos) | 0.0834 ± 0.0002 |
| Dissociation probe — content mass / period mass | 0.0310 / 0.8096 (**positional**, 3/3 seeds) |

**This is the first end-to-end path-patching result in this repository**: the
head that the corrected detector finds is also the head that carries the task's
answer. Ablating it costs 59% of the logit difference; path patching — which
isolates the head's direct contribution to the logits, with every other head,
every MLP and the head's own indirect effects kept clean — attributes 71% of
that to it.

**Re-measured after the seeding fix.** The first measurement (2026-10-20) was 0.4445 ± 0.0425 for the
ablation and 0.8215 ± 0.1255 for path patching, on checkpoints trained before the model was seeded
before construction (kept as `results/exp4_standard_pre_seedfix.json`). On the re-trained checkpoints
the ablation effect is higher and path patching lower, each by more than the earlier standard
deviation: the two interventions measure the same head from two angles, and the split between
"what removing it costs" and "how much of that cost is its direct effect" is not stable across
initializations, even though the finding (one first-layer head carries the answer, positionally)
is.

**What the interventions do not settle**: the *mechanism* of the copy. The
dissociation probe says the head copies from a fixed offset rather than from
the previous occurrence of the same token (see Rung 1 and
[ADR-0032](../../../docs/adr/0032-induction-detector-and-the-positional-shortcut.md)),
and the K-composition between layers stays far below its 0.4 bar (Rung 1), so this is a
single-head circuit on a periodic task, not the two-step induction circuit.

### Quick-mode 3-seed manifest, 2026-08-02 (re-measured 2026-11-17)

(`vocab_size=64, seq_len=12, d_model=32, epochs=500`):

| Metric | Value (mean ± std, n=3) |
|--------|--------------------------|
| Final val accuracy | 0.446 ± 0.039 |
| Mean activation-patching recovery (10 layer/position combos) | 0.203 ± 0.005 |
| Induction heads detected | **RETRACTED — uninterpretable** (this rung's detector measured `attn_probs.diagonal(offset=1)`, the strict upper triangle of a causal softmax: identically zero. See the Honesty Ledger's 2026-10-19 entry) |
| Head ablation / path patching | not run (no head to target) |

Dated correction 2026-09-06 (a later audit pass): this row previously read `0 / 8`.
The manifest ran `n_layers=2, n_heads=2` (4 heads total). Superseded on
2026-10-19: the count itself was never a measurement — this rung's detector
could not fire on any model, so "0 / 4" and Rung 1's "0 / 8" were both
statements about broken code.

Activation patching runs cleanly and finds a real, small, consistent recovery signal
(~0.20, not zero) even without a detected induction head — some circuit sensitivity exists
at these (layer, position) combinations. In the quick manifest, head ablation and path
patching were skipped (no head to target), so path patching's implementation was
validated only by its unit tests (self-patch-is-zero, runs-and-returns-expected-keys);
the 2026-10-20 cascade run above closes that gap on a real head.

**Method**:
1. Analyse the model Rung 1 trained (`--from-checkpoint`, the default for the
   cascade) or train one here; detect induction heads with the shared detector
   on the copy offset `q-(L-1)`, confirmed by the K-composition mechanism.
2. **Residual stream activation patching**: hook the block's attention module
   (its output is already post-`W_O`) to override `resid_mid` at a given (layer,
   position) from a corrupted run — a second, disjoint batch from the same task
   generator, not a within-sequence permutation (which destroys the induction
   structure and leaves no well-defined correct answer). Metric:
   `logits[answer] − logits[counterfactual]` against each batch's real
   next-token label. The attention-only model (no MLP) is patched by
   overriding the block output at the target position, which is the exact
   analogue of the same intervention.
3. **Path patching**: isolate a single head's *direct* effect on the logits by decomposing
   `attn_out` through `W_O`'s per-head column blocks and swapping only that head's
   contribution to the final residual stream — everything else (other heads, all MLPs,
   this head's own indirect effects through later layers) stays clean.
4. **Head-level zero ablation**: `head_mask` zeroes a head's contribution before `W_O`.

All three interventions carry falsification tests: self-patching (corrupted == clean) must
be an exact no-op for both activation and path patching
(`tests/test_exp4_circuit_patching.py`), and patching against a genuinely different run
must move the logit diff somewhere.

**Outputs**: `portfolio/figures/exp4_attention_patterns.png`,
`portfolio/figures/exp4_patching_results.png`,
`portfolio/figures/exp4_head_ablation.png` — all three regenerated on
2026-10-20 from the **standard-scale checkpoint** (the GPU run's
`exp1_checkpoint_seed0.pt`, epoch 3000), not from a quick-mode model: the
head-ablation figure is the one that used to be missing, because head
ablation is skipped whenever 0 induction heads are detected, and the cascade
had never had a head to point at. It does now. The patching figure was
regenerated again on 2026-12-15 from the same seed-0 checkpoint after the
2026-11-17 re-measure, with readable tick labels; its numbers match the
`results/exp4_standard.json` seed-0 metrics.

**Reference**: Wang et al., "Interpretability in the Wild: a Circuit for Indirect Object Identification in GPT-2 small," ICLR 2023. Zhang & Nanda, "Towards Best Practices of Activation Patching," ICLR 2024 — the corrective paper for exactly the site/metric mistakes found here.

---
description: "Head ablation, activation patching and path patching written by hand and run on a real head"
tags: [circuit-patching, activation-patching, path-patching, mechanistic-interpretability]
phase: 1
rung: 4
---

# Rung 4: circuit patching

**Question.** Do hand-written causal interventions agree on which head does the work?

**Answer: yes, on the copying head of Rung 1**, using the checkpoint that rung trained, three seeds. The
effect is the fall of `logit(answer) − logit(counterfactual)`.

| Intervention | Effect |
|---|---|
| Remove the head (zero ablation) | 0.590 ± 0.140 |
| Replace only its direct path to the logits (path patching) | 0.705 ± 0.041 |
| Replace the residual stream at one layer and position (mean recovery) | 0.083 ± 0.000 |

<!-- manifest: results/exp4_standard.json -->

![Head ablation and path patching on Rung 1's checkpoint](../../figures/exp4_patching_results.png)

The head copies by a fixed offset, so this validates the *method*, not an induction circuit. The first
two numbers move with the seed: training the models again changed each by more than its earlier spread.

## How each intervention works

- **Head ablation** zeroes one head before `W_O` mixes the heads together. Zeroing afterwards removes an
  arbitrary subspace, not a head.
- **Activation patching** replaces the residual stream after attention with the one from a corrupted run.
- **Path patching** swaps only one head's contribution to the final residual stream, through its own
  columns of `W_O`. Other heads, MLPs and the head's indirect effects stay clean.

Each has a test that must fail on a broken version: patching a run with itself changes nothing, and
ablating every head equals a model without attention.

## The mistakes worth knowing

Before 2026-08-01 none of this intervened on what it claimed. The ablation acted after `W_O`, the patch
never reached the residual stream, and the metric was `top1 − top2`, which measures confidence and
not correctness. Later the head detector here turned out to read the upper triangle of a causal attention
matrix, which is always zero. [Reconstruction](../../../vault/05_llm_engineering/proofs/intervention-validity.md),
[Honesty Ledger](../../LEDGER.md).

## Limits

One head, one synthetic task. A small training configuration without a target head is kept as a smoke
test <!-- manifest: results/exp4_circuit_patching.json --> and carries no claim. The same tools meet a
real model in [Rung 7](../rung-7-gpt2-small/index.md).

**Reproduce:** `make reproduce-patching`. References: Wang et al. 2023; Goldowsky-Dill et al. 2023 for path
patching; Zhang and Nanda 2024 on how patching goes wrong.

---
title: "Attribution Patching (AtP)"
tags: [type/lesson, phase/4, state/consolidated]
created: 2026-10-11
---

## Attribution Patching (AtP)

## What it is

A gradient-based approximation of activation patching (Nanda 2023; Syed et al. 2023; AtP*, Kramár et al. 2024). Where
activation patching *runs* a second forward pass for every patched site,
attribution patching differentiates the metric with respect to each activation
in the clean run and multiplies that gradient by `corrupted - clean` — one backward
pass instead of N forward passes.

## Why it exists

Full activation patching costs `O(number of sites)` forward passes. On a 4-layer,
8-head model with 128 positions that is thousands of interventions, and
attribution patching trades most of that compute for one backward pass. It is
the standard way to get a *ranking* of edges cheaply before spending compute on
the exact ones.

## How it relates to what this repo does

Three interventions, increasing in cost and decreasing in approximation:

| Method | What it perturbs | Cost | Where it lives here |
|---|---|---|---|
| Activation patching | residual-stream at a `(layer, position)` | `O(sites)` forwards | `src/experiments/exp4_circuit_patching.py::run_activation_patching` |
| Path patching | the direct edge from a head to the logits, through `W_O` | `O(edges)` forwards | `run_path_patching_to_logits` |
| **Attribution patching** | the gradient *at* the site | 1 backward | `src/experiments/exp10_gpt2_atp.py::atp_scores` (GPT-2 small) |

Attribution patching's approximation is additive: it assumes the logit changes
linearly in the activation delta. That assumption is defensible for small
interventions and breaks when the metric is curved between the clean and the corrupted value, for
example where an attention softmax is saturated.

## Status in this repo

**Implemented for GPT-2 small and checked against the exact measure** (2026-12-11,
[[docs/adr/0040-gpt2-attribution-patching]]). Until then this section said the method was not
implemented: the toy circuits here were single-head positional copies, with nothing to rank, so it
was run on the indirect-object task of a pretrained model instead.

<!-- manifest: results/gpt2_atp.json -->

Over the 144 heads the estimate's rank correlation with activation patching is 0.964 ± 0.009, two of
the three name movers are in its top 10, and it costs 2.3% of the exact measurement. L9H6 is near the
bottom under both measures, although its one-hop direct effect ranks second
([[portfolio/RESULTS]]). One model, one task: nothing here shows where the linear approximation
breaks.

## How it is computed here

1. Run the corrupted prompts once and keep every head's output (the input of `c_proj`).
2. Run the clean prompts, compute `logit[IO] - logit[S]`, and call `backward()` once. The weights
   are frozen, so the embedding output is made the root of the graph.
3. A head's score is `(z_corrupt - z_clean) . gradient`, summed over positions and head dimensions.
4. Check it against activation patching on the same heads, one forward pass each. Without that
   check the scores are unverified numbers.

## Links

- [[vault/04_nlp_and_transformers/notes/activation-patching]] — the exact intervention this approximates
- [[vault/04_nlp_and_transformers/notes/path-patching]] — the head-level edge version
- [[vault/05_llm_engineering/proofs/intervention-validity]] — what makes any of these interventions mean anything
- [[vault/05_llm_engineering/proofs/intervention-validity]] — the Phase 5 companion proof
- [[portfolio/RESULTS]] — Rung 6, and the ACDC descope

## Open questions

- #question At what intervention size does attribution patching's ranking diverge from exact patching's, on this model family?

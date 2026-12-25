---
tags: [type/moc, phase/4, state/consolidated]
---

# Checklist — Phase 4 · NLP & Transformers (LOAD-BEARING for MI)

Operational subset of the [[vault/00_meta/02_skill-tree|skill tree]]. Check an item only with an exercise **+** linked proof. Detailed items: [[vault/00_meta/01_roadmap]].

**This is the most important phase for the MI thesis.** Every skill here directly feeds the capstone. The goal is not just to *use* transformers, but to *read* them — decompose attention into QK/OV circuits, identify induction heads, perform causal interventions.

## Phase gate
- [~] **Gate proof to redo.** The old one listed SAE results that no run produced; its replacement was written by the assistant on 2026-12-23. (gate proof: [[vault/04_nlp_and_transformers/proofs/circuit-analysis-complete]], task in [[vault/00_meta/07_your-turn]])

## Core Transformer Architecture
- [~] BPE tokenizer: implementation from scratch (note: [[vault/04_nlp_and_transformers/notes/bpe-tokenizer]], code: `src/models/bpe_tokenizer.py`) — exercise: [[vault/04_nlp_and_transformers/exercises/ex-04-bpe-from-scratch]]; proof: [[vault/04_nlp_and_transformers/proofs/bpe-is-lossless-and-ordered]]
- [x] Self-attention: scaled dot-product, implementation in PyTorch (code: `src/models/decoder_only_transformer.py`) — exercise: [[vault/04_nlp_and_transformers/exercises/ex-01-transformer-from-scratch]]; proof: [[vault/04_nlp_and_transformers/proofs/attention-rope-and-the-cache]]
- [x] Multi-head attention: concatenation, projection (code: `src/models/decoder_only_transformer.py`) — exercise: [[vault/04_nlp_and_transformers/exercises/ex-01-transformer-from-scratch]]; proof: [[vault/04_nlp_and_transformers/proofs/attention-rope-and-the-cache]]
- [x] Positional encoding: RoPE (code: `src/models/decoder_only_transformer.py`) — exercise: [[vault/04_nlp_and_transformers/exercises/ex-01-transformer-from-scratch]]; proof: [[vault/04_nlp_and_transformers/proofs/attention-rope-and-the-cache]]
- [x] Decoder-only transformer: causal masking, autoregressive generation, full implementation (code: `src/models/decoder_only_transformer.py`) — exercise: [[vault/04_nlp_and_transformers/exercises/ex-01-transformer-from-scratch]]; proof: [[vault/04_nlp_and_transformers/proofs/attention-rope-and-the-cache]]
- [~] Encoder-only (BERT): masked language modeling, bidirectional context (breadth)
- [~] Scaling Laws: Kaplan & Chinchilla — compute-optimal training (note: [[vault/04_nlp_and_transformers/notes/scaling-laws]])
- [~] Sampling: temperature and top-k for generation (top-p is not implemented) (built into `DecoderOnlyTransformer.generate()`)

## Mechanistic Interpretability (Core MI Skills)
- [x] QK/OV circuit decomposition — exercise: [[vault/04_nlp_and_transformers/exercises/ex-02-induction-head-detection]]; proof: [[vault/04_nlp_and_transformers/proofs/qk-ov-decomposition]]
- [x] **Residual stream as communication channel** — exercise: [[vault/04_nlp_and_transformers/exercises/ex-01-transformer-from-scratch]]; proof: [[vault/04_nlp_and_transformers/proofs/residual-stream-communication-channel]]
- [x] **Induction heads** — exercise: [[vault/04_nlp_and_transformers/exercises/ex-02-induction-head-detection]]; proof: [[vault/04_nlp_and_transformers/proofs/circuit-analysis-complete]]
- [x] **Logit lens** — exercise: [[vault/04_nlp_and_transformers/exercises/ex-01-transformer-from-scratch]]; proof: [[vault/04_nlp_and_transformers/proofs/logit-lens]]
- [x] **Activation patching** — exercise: [[vault/04_nlp_and_transformers/exercises/ex-03-activation-patching]]; proof: [[vault/04_nlp_and_transformers/proofs/circuit-analysis-complete]]
- [x] **Path patching** — trace effects along specific edges in the computational graph (note: [[vault/04_nlp_and_transformers/notes/path-patching]]) — exercise: [[vault/04_nlp_and_transformers/exercises/ex-03-activation-patching]]; proof: [[vault/04_nlp_and_transformers/proofs/circuit-analysis-complete]]
- [~] **Attribution patching (AtP)** — implemented and checked against activation patching in Rung 6 (note: [[vault/04_nlp_and_transformers/notes/attribution-patching]]); no exercise or proof of mine yet

## Tooling
- [-] **TransformerLens:** (descoped 2026-11-17: the library was never used; the repository's hooks are hand-written and are validated against the Hugging Face reference on GPT-2 small instead, see [[docs/adr/0034-gpt2-small-real-model-test]]) HookedTransformer, hook points, ActivationCache, built-in patching (note: [[vault/04_nlp_and_transformers/notes/mi-tooling]])
- [-] (descoped: the dependency was dropped 2026-08-01 because nothing imported it (`pyproject.toml`); the repository trains its own SAE in `exp5`) **SAELens:** training and loading sparse autoencoders (same note)
- [-] **nnsight:** (descoped 2026-10-11: no remote execution needed, see the descope register) PyTorch-compatible intervention graphs (optional, for larger models) (same note)
- [-] (descoped: the dependency was dropped 2026-08-01 because nothing imported it (`pyproject.toml`); the figures are drawn by the experiments) **circuitsvis:** attention-pattern visualization (same note)

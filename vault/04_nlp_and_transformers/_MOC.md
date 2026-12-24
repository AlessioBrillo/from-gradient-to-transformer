---
tags: [type/moc, phase/4, state/consolidated]
---

# Phase 4 · NLP & Transformers — MOC (LOAD-BEARING for MI)

Index and links for this phase. Detailed topics/resources/exercises: see [[vault/00_meta/01_roadmap]] (corresponding section).

**This is the most important phase for the MI thesis.** Every concept here directly feeds the capstone. The goal is to learn to *read* transformers: QK/OV circuits, induction heads, logit lens, activation patching.

## Notes (lessons)
- [[vault/04_nlp_and_transformers/notes/self-and-multi-head-attention|Self-Attention and Multi-Head Attention]] — scaled dot-product attention, the head split, and the causal mask.
- [[vault/04_nlp_and_transformers/notes/positional-encoding-and-rope|Positional Encoding and RoPE]] — why relative position, the chunk-vs-interleaved trap, and the KV-cache offset.
- [[vault/04_nlp_and_transformers/notes/decoder-only-architecture|Decoder-Only Architecture]] — the full stack, `generate()`, and the hook cache every analysis reads.
- [[vault/04_nlp_and_transformers/notes/attribution-patching|Attribution Patching (AtP)]] — the gradient shortcut, implemented and checked against activation patching in Rung 6
- [[vault/04_nlp_and_transformers/notes/encoder-only-bert|Encoder-Only Models (BERT)]] — the deliberate gap, and why the MI thesis rules it out.
- [[vault/04_nlp_and_transformers/notes/induction-extended-run|Induction: Extended Run]] — the 10k-epoch scaled run that failed to produce a head; the standing negative.
- [[vault/04_nlp_and_transformers/notes/superposition-and-feature-capacity|Superposition and Feature Capacity]] — why more features than dimensions forces non-orthogonal directions (Rung 3's premise).
- [[vault/04_nlp_and_transformers/notes/qk-ov-circuits|QK/OV Circuit Decomposition — The Central Abstraction]]
- [[vault/04_nlp_and_transformers/notes/induction-heads|Induction Heads — The Mechanism of In-Context Learning]]
- [[vault/04_nlp_and_transformers/notes/activation-patching|Activation Patching — Causal Intervention for Circuit Discovery]]
- [[vault/04_nlp_and_transformers/notes/bpe-tokenizer|BPE Tokenizer — From Scratch]]
- [[vault/04_nlp_and_transformers/notes/scaling-laws|Scaling Laws — Kaplan & Chinchilla]]
- [[vault/04_nlp_and_transformers/notes/path-patching|Path Patching — Tracing Causal Edges]]
- [[vault/04_nlp_and_transformers/notes/mi-tooling|MI Tooling — TransformerLens, SAELens, nnsight, CircuitsVis]]

## Exercises
- [[vault/04_nlp_and_transformers/exercises/ex-01-transformer-from-scratch|Build a Decoder-Only Transformer from Scratch]]
- [[vault/04_nlp_and_transformers/exercises/ex-02-induction-head-detection|Identify Induction Heads via Attention Patterns]]
- [[vault/04_nlp_and_transformers/exercises/ex-03-activation-patching|Activation Patching to Verify Circuit Components]]
- [[vault/04_nlp_and_transformers/exercises/ex-04-bpe-from-scratch|A byte-level BPE tokenizer that does not lose text]] (written by Claude)

## Proofs to myself
- [[vault/04_nlp_and_transformers/proofs/attention-rope-and-the-cache|Proof: attention, RoPE and the cache are correct]] (written by Claude)
- [[vault/04_nlp_and_transformers/proofs/bpe-is-lossless-and-ordered|Proof: byte-level BPE is lossless and ordered]] (written by Claude)
- [[vault/04_nlp_and_transformers/proofs/qk-ov-decomposition|QK/OV Circuit Decomposition]]
- [[vault/04_nlp_and_transformers/proofs/residual-stream-communication-channel|Residual Stream as Communication Channel]]
- [[vault/04_nlp_and_transformers/proofs/logit-lens|Logit Lens — Reading the Residual Stream]]
- [[vault/04_nlp_and_transformers/proofs/circuit-analysis-complete|Gate Proof: Complete Circuit Analysis Pipeline]]

## Phase checklist → [[vault/04_nlp_and_transformers/checklist]]

## Links
- ⬅️ [[vault/03_deep_learning/_MOC|Phase 3 · Deep Learning]]
- ➡️ [[vault/05_llm_engineering/_MOC|Phase 5 · LLM Engineering (Model Instrumentation)]]
- 🔬 [[vault/07_capstone/README|Capstone: Apply all MI skills]]

---
tags: [type/moc, phase/4, state/consolidated]
---

# Phase 4 · NLP & Transformers — MOC (LOAD-BEARING for MI)

Index and links for this phase. Detailed topics/resources/exercises: see [[00_meta/01_roadmap]] (corresponding section).

**This is the most important phase for the MI thesis.** Every concept here directly feeds the capstone. The goal is to learn to *read* transformers: QK/OV circuits, induction heads, logit lens, activation patching.

## Notes (lessons)
- [[04_nlp_and_transformers/notes/self-and-multi-head-attention|Self-Attention and Multi-Head Attention]] — scaled dot-product attention, the head split, and the causal mask.
- [[04_nlp_and_transformers/notes/positional-encoding-and-rope|Positional Encoding and RoPE]] — why relative position, the chunk-vs-interleaved trap, and the KV-cache offset.
- [[04_nlp_and_transformers/notes/decoder-only-architecture|Decoder-Only Architecture]] — the full stack, `generate()`, and the hook cache every analysis reads.
- [[04_nlp_and_transformers/notes/attribution-patching|Attribution Patching (AtP)]] — the gradient shortcut, implemented and checked against activation patching in Rung 6
- [[04_nlp_and_transformers/notes/encoder-only-bert|Encoder-Only Models (BERT)]] — the deliberate gap, and why the MI thesis rules it out.
- [[04_nlp_and_transformers/notes/induction-extended-run|Induction: Extended Run]] — the 10k-epoch scaled run that failed to produce a head; the standing negative.
- [[04_nlp_and_transformers/notes/superposition-and-feature-capacity|Superposition and Feature Capacity]] — why more features than dimensions forces non-orthogonal directions (Rung 3's premise).
- [[04_nlp_and_transformers/notes/qk-ov-circuits|QK/OV Circuit Decomposition — The Central Abstraction]]
- [[04_nlp_and_transformers/notes/induction-heads|Induction Heads — The Mechanism of In-Context Learning]]
- [[04_nlp_and_transformers/notes/activation-patching|Activation Patching — Causal Intervention for Circuit Discovery]]
- [[04_nlp_and_transformers/notes/bpe-tokenizer|BPE Tokenizer — From Scratch]]
- [[04_nlp_and_transformers/notes/scaling-laws|Scaling Laws — Kaplan & Chinchilla]]
- [[04_nlp_and_transformers/notes/path-patching|Path Patching — Tracing Causal Edges]]
- [[04_nlp_and_transformers/notes/mi-tooling|MI Tooling — TransformerLens, SAELens, nnsight, CircuitsVis]]

## Exercises
- [[04_nlp_and_transformers/exercises/ex-01-transformer-from-scratch|Build a Decoder-Only Transformer from Scratch]]
- [[04_nlp_and_transformers/exercises/ex-02-induction-head-detection|Identify Induction Heads via Attention Patterns]]
- [[04_nlp_and_transformers/exercises/ex-03-activation-patching|Activation Patching to Verify Circuit Components]]
- [[04_nlp_and_transformers/exercises/ex-04-bpe-from-scratch|A byte-level BPE tokenizer that does not lose text]] (written by Claude)

## Proofs to myself
- [[04_nlp_and_transformers/proofs/attention-rope-and-the-cache|Proof: attention, RoPE and the cache are correct]] (written by Claude)
- [[04_nlp_and_transformers/proofs/bpe-is-lossless-and-ordered|Proof: byte-level BPE is lossless and ordered]] (written by Claude)
- [[04_nlp_and_transformers/proofs/qk-ov-decomposition|QK/OV Circuit Decomposition]]
- [[04_nlp_and_transformers/proofs/residual-stream-communication-channel|Residual Stream as Communication Channel]]
- [[04_nlp_and_transformers/proofs/logit-lens|Logit Lens — Reading the Residual Stream]]
- [[04_nlp_and_transformers/proofs/circuit-analysis-complete|Gate Proof: Complete Circuit Analysis Pipeline]]

## Phase checklist → [[04_nlp_and_transformers/checklist]]

## Links
- ⬅️ [[03_deep_learning/_MOC|Phase 3 · Deep Learning]]
- ➡️ [[05_llm_engineering/_MOC|Phase 5 · LLM Engineering (Model Instrumentation)]]
- 🔬 [[07_capstone/README|Capstone: Apply all MI skills]]

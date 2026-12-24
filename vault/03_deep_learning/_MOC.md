---
tags: [type/moc, phase/3, state/consolidated]
---

# Phase 3 · Deep Learning — MOC

Index and links for this phase. Detailed topics/resources/exercises: see [[vault/00_meta/01_roadmap]] (corresponding section).

**MI framing:** Training dynamics are central to grokking — delayed generalization, phase transitions, the critical role of weight decay in circuit formation. Understanding optimization from the inside is essential for the capstone.

## Notes (lessons)
- [[vault/03_deep_learning/notes/backpropagation-from-scratch|Backpropagation from Scratch]]
- [[vault/03_deep_learning/notes/training-dynamics-and-grokking|Training Dynamics and Grokking]]
- [[vault/03_deep_learning/notes/rnn-from-scratch|RNN From Scratch — Why Attention Exists]]
- [[vault/03_deep_learning/notes/cnn-basics|CNN Basics — Convolution, Pooling, Architecture]]

## Exercises
- [[vault/03_deep_learning/exercises/ex-01-micrograd|Build micrograd: Autograd from Scratch]]
- [[vault/03_deep_learning/exercises/ex-02-rnn-and-cnn|RNN and CNN for Context]]
- [[vault/03_deep_learning/exercises/ex-03-adamw-and-schedules|AdamW and a cosine schedule from scratch]] (written by Claude)
- [[vault/03_deep_learning/exercises/ex-04-training-loop-and-accumulation|A training loop and gradient accumulation]] (written by Claude)

## Proofs to myself
- [[vault/03_deep_learning/proofs/gradient-flow-and-architectures|Gate Proof: Gradient Flow and Architecture Design]]
- [[vault/03_deep_learning/proofs/weight-decay-and-the-cleanup-phase|Why decoupled weight decay drives the cleanup phase]] (written by Claude)
- [[vault/03_deep_learning/proofs/gradient-accumulation-is-the-large-batch|Gradient accumulation equals the large batch]] (written by Claude)

## Phase checklist → [[vault/03_deep_learning/checklist]]

## Links
- ⬅️ [[vault/02_classical_ml/_MOC|Phase 2 · Classical ML]]
- ➡️ [[vault/04_nlp_and_transformers/_MOC|Phase 4 · NLP & Transformers]]
- 🔬 [[vault/07_capstone/README|MI Connection: Grokking dynamics in capstone]]

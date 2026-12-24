---
tags: [type/moc, phase/5, state/review]
---

# Phase 5 · LLM Engineering — MOC (reframed: Model Instrumentation)

Index and links for this phase. Detailed topics/resources/exercises: see [[vault/00_meta/01_roadmap]] (corresponding section).

**Reframing:** The focus is on the engineering that powers MI research — hooks, activation caching, deterministic inference, synthetic dataset construction for circuit tasks.

## Notes (lessons)
- [[vault/05_llm_engineering/notes/01-transformer-lens-hooks|TransformerLens Hooks and Model Instrumentation]]
- [[vault/05_llm_engineering/notes/02-deterministic-inference|Deterministic Inference for Reproducible Research]]
- [[vault/05_llm_engineering/notes/03-activation-harvesting|Activation Harvesting at Scale]]
- [[vault/05_llm_engineering/notes/04-circuit-datasets|Synthetic Dataset Construction for Circuit Tasks]]

## Exercises
- [[vault/05_llm_engineering/exercises/ex-01-hook-instrumentation|Hook-Based Activation Capture]]
- [[vault/05_llm_engineering/exercises/ex-02-activation-harvesting|Activation Harvesting Across Prompts]]
- [[vault/05_llm_engineering/exercises/ex-03-circuit-dataset|Synthetic Circuit Dataset Construction]]

## Proofs to myself
- [[vault/05_llm_engineering/proofs/intervention-validity|Intervention Validity]] — what an activation must satisfy for a patch to mean anything.
- [[vault/05_llm_engineering/proofs/superposition-setup-validity|Superposition Setup Validity]] — the root cause of Rung 3's original non-reproduction (no real bottleneck).
- [[vault/05_llm_engineering/proofs/hook-intervention|Hook Intervention Changes Model Output]]
- [[vault/05_llm_engineering/proofs/determinism-necessity|Determinism is Necessary for Reproducible Activation Analysis]]
- [[vault/05_llm_engineering/proofs/activation-patching|Activation Patching Localizes Model Behavior]]

## Phase checklist → [[vault/05_llm_engineering/checklist]]

## Links
- ⬅️ [[vault/04_nlp_and_transformers/_MOC|Phase 4 · NLP & Transformers]]
- ➡️ [[vault/06_production_ai/_MOC|Phase 6 · Production AI (Research Infra)]]
- 🔬 [[vault/07_capstone/README|Capstone: Apply instrumentation skills]]

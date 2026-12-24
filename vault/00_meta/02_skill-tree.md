---
tags: [moc, skills, checklist]
---

# Skill Tree — Competence Tree

## The rule (single source; every other page links here)

A skill is checked `[x]` **only when a linked exercise or proof carries `authorship: user` or `co`**:
the repository owner wrote it, or rewrote real parts of it. A skill whose linked exercises and
proofs are all `authorship: claude` stays `[~]`, however good they are. Research items (Rungs 1 to 7)
are `[x]` on a manifest or deliverable instead, as before. A checked box without a proof is a lie you
tell yourself, and a proof you did not write is a proof of the assistant's skill, not yours.

Legend: `[ ]` todo · `[~]` studied or implemented, or covered only by assistant-written material, not yet verified by something I wrote · `[x]` verified (see the rule; enforced by `make vault-check`) · `[-]` descoped with a dated reason.

Nine exercises and proofs were written by an AI assistant on 2026-11-17 to close gaps this rule exposed. They carry `authorship: claude` and say so at the top. They stay as reference; [[vault/00_meta/07_your-turn]] is the way to turn their skills back to `[x]`. The owner labelled every other exercise and proof on 2026-12-24, and `make vault-check` now requires the label.

## Phase 1 — Foundations
- [x] Applied linear algebra (NumPy) — proof: [[vault/01_foundations/proofs/linear-algebra-foundations]] (exercises: [[vault/01_foundations/exercises/2d-transformation-analysis]], [[vault/01_foundations/exercises/dot-products-norms-and-basis-change]])
- [x] Gradient + chain rule (gradient check) — proof: [[vault/01_foundations/proofs/chain-rule-and-gradient-check]] (exercise: [[vault/01_foundations/exercises/gradient-verification]])
- [x] Probability and MLE — proof: [[vault/01_foundations/proofs/probability-and-mle]] (exercises: [[vault/01_foundations/exercises/maximum-likelihood-estimation-in-practice]], [[vault/01_foundations/exercises/probability-sampling-and-expectation]])
- [x] Information theory (entropy, cross-entropy, KL divergence) — proof: [[vault/01_foundations/proofs/information-theory-foundations]] (exercise: [[vault/01_foundations/exercises/cross-entropy-from-first-principles]])
- [x] pandas + EDA + visualization — proof: [[vault/01_foundations/proofs/pandas-eda-proof]] (exercise: [[vault/01_foundations/exercises/pipeline-eda-and-visualization]])
- [x] SQL + data pipeline basics — proof: [[vault/01_foundations/proofs/sql-data-fundamentals]] (exercise: [[vault/01_foundations/exercises/sql-queries-for-ml]])
- [x] Git + reproducible environment — note: [[vault/01_foundations/notes/git-and-reproducible-environments]] — exercise: [[vault/06_production_ai/exercises/ex-02-results-manifest]]; proof: [[vault/06_production_ai/proofs/reproducible-from-clean-clone]]

### MI forward-links from foundations
> These links connect Phase 1 concepts to their mechanistic interpretability analogues:
> - Vector spaces → [[vault/04_nlp_and_transformers/_MOC|residual stream as a shared vector space]]
> - Change of basis → projecting activations onto feature directions
> - SVD → low-rank QK/OV attention factorizations
> - Information theory → cross-entropy loss in language modeling
> - Numerical gradient check → gradient-based attribution patching (AtP)

## Phase 2 — Classical ML
- [x] Linear/logistic regression (linear feature intuition) — proof: [[vault/02_classical_ml/proofs/linear-logistic-regression]] (exercise: [[vault/02_classical_ml/exercises/ex-01-linear-and-logistic-regression]])
- [x] Trees / ensembles / boosting — proof: [[vault/02_classical_ml/proofs/trees-ensembles-pca]] (exercise: [[vault/02_classical_ml/exercises/ex-02-decision-trees-and-ensembles]], code: `src/models/tree_model.py`)
- [~] Support Vector Machines (margin, kernel trick — circuit intuition) — note: [[vault/02_classical_ml/notes/svm-and-margin]]
- [~] Naive Bayes — exercise: [[vault/02_classical_ml/exercises/ex-04-gradient-boosting-and-naive-bayes]]
- [~] Cross-validation + correct metrics — code: `src/evaluation/metrics.py` — exercise: [[vault/02_classical_ml/exercises/ex-05-metrics-cross-validation-and-leakage]]; proof: [[vault/02_classical_ml/proofs/cross-validation-estimates-and-leakage]]
- [x] Bias/variance diagnosis — note: [[vault/02_classical_ml/notes/bias-variance-and-evaluation]] — exercise: [[vault/02_classical_ml/exercises/ex-04-gradient-boosting-and-naive-bayes]]; proof: [[vault/01_foundations/proofs/bias-variance-decomposition]]
- [x] PCA / dictionary learning — **conceptual ancestor of sparse autoencoders** — proof: [[vault/02_classical_ml/proofs/trees-ensembles-pca]] (exercise: [[vault/02_classical_ml/exercises/ex-03-pca-and-feature-geometry]], code: `src/models/pca.py`)

## Phase 3 — Deep Learning
- [x] Backprop from scratch (micrograd) — code: `src/training/micrograd.py` (exercise: [[vault/03_deep_learning/exercises/ex-01-micrograd]]) — proof: [[vault/01_foundations/proofs/chain-rule-and-gradient-check]]
- [~] PyTorch training loop from memory — note: [[vault/03_deep_learning/notes/backpropagation-from-scratch]] — exercise: [[vault/03_deep_learning/exercises/ex-04-training-loop-and-accumulation]]; proof: [[vault/03_deep_learning/proofs/gradient-accumulation-is-the-large-batch]]
- [~] Optimization (Adam/AdamW, LR schedulers) — note: [[vault/03_deep_learning/notes/training-dynamics-and-grokking]] — exercise: [[vault/03_deep_learning/exercises/ex-03-adamw-and-schedules]]; proof: [[vault/03_deep_learning/proofs/weight-decay-and-the-cleanup-phase]]
- [~] Regularization (dropout, norm, **weight decay — critical for grokking**) — same note — exercise: [[vault/03_deep_learning/exercises/ex-03-adamw-and-schedules]]; proof: [[vault/03_deep_learning/proofs/weight-decay-and-the-cleanup-phase]]
- [~] **Grokking dynamics: delayed generalization, phase transitions, progress measures** — same note — exercise: [[vault/03_deep_learning/exercises/ex-03-adamw-and-schedules]]; proof: [[vault/03_deep_learning/proofs/weight-decay-and-the-cleanup-phase]]
- [x] RNN/LSTM (vanishing gradient context for why attention matters) — note: [[vault/03_deep_learning/notes/rnn-from-scratch]], exercise: [[vault/03_deep_learning/exercises/ex-02-rnn-and-cnn]] — proof: [[vault/03_deep_learning/proofs/gradient-flow-and-architectures]]

## Phase 4 — NLP & Transformers (LOAD-BEARING for MI)
- [~] BPE tokenizer from scratch — code: `src/models/bpe_tokenizer.py` — exercise: [[vault/04_nlp_and_transformers/exercises/ex-04-bpe-from-scratch]]; proof: [[vault/04_nlp_and_transformers/proofs/bpe-is-lossless-and-ordered]]
- [x] Self-attention implemented (scaled dot-product) — code: `src/models/decoder_only_transformer.py` — exercise: [[vault/04_nlp_and_transformers/exercises/ex-01-transformer-from-scratch]]; proof: [[vault/04_nlp_and_transformers/proofs/attention-rope-and-the-cache]]
- [x] Multi-head + positional encoding (RoPE) — code: `src/models/decoder_only_transformer.py` — exercise: [[vault/04_nlp_and_transformers/exercises/ex-01-transformer-from-scratch]]; proof: [[vault/04_nlp_and_transformers/proofs/attention-rope-and-the-cache]]
- [x] Decoder-only transformer from scratch (causal masking) — code: `src/models/decoder_only_transformer.py` — exercise: [[vault/04_nlp_and_transformers/exercises/ex-01-transformer-from-scratch]]; proof: [[vault/04_nlp_and_transformers/proofs/attention-rope-and-the-cache]]
- [x] **QK/OV circuit decomposition** — proof: [[vault/04_nlp_and_transformers/proofs/qk-ov-decomposition]] — exercise: [[vault/04_nlp_and_transformers/exercises/ex-02-induction-head-detection]]
- [x] **Residual stream as communication channel** — proof: [[vault/04_nlp_and_transformers/proofs/residual-stream-communication-channel]] — exercise: [[vault/04_nlp_and_transformers/exercises/ex-01-transformer-from-scratch]]
- [x] **Induction heads: prefix-matching + copying mechanism** — proof: [[vault/04_nlp_and_transformers/proofs/circuit-analysis-complete]] — exercise: [[vault/04_nlp_and_transformers/exercises/ex-02-induction-head-detection]]; proof: [[vault/04_nlp_and_transformers/proofs/circuit-analysis-complete]]
- [x] **Logit lens: projecting residual stream to vocabulary** — proof: [[vault/04_nlp_and_transformers/proofs/logit-lens]] — exercise: [[vault/04_nlp_and_transformers/exercises/ex-01-transformer-from-scratch]]
- [x] **Activation patching / path patching** — proof: [[vault/04_nlp_and_transformers/proofs/circuit-analysis-complete]], [[vault/05_llm_engineering/proofs/intervention-validity]]. — exercise: [[vault/04_nlp_and_transformers/exercises/ex-03-activation-patching]]
  Both had real bugs (wrong patch site, wrong metric; path patching had no implementation at all) fixed 2026-08-01 — see the intervention-validity proof.
  Attribution patching (AtP) is a distinct gradient-based approximation and is implemented in Rung 6 (ADR-0040) — see the Research Skills section below.
- [-] **TransformerLens: HookedTransformer, hook points, ActivationCache** (descoped 2026-11-17: the library was never used; the repository's hooks are hand-written and are validated against the Hugging Face reference on GPT-2 small instead, see [[docs/adr/0034-gpt2-small-real-model-test]]) — note: [[vault/04_nlp_and_transformers/notes/mi-tooling]]
- [~] Scaling Laws (Kaplan, Chinchilla) — note: [[vault/04_nlp_and_transformers/notes/scaling-laws]]
- [ ] Computational optimizations (FlashAttention, KV cache) — breadth

## Phase 5 — LLM Engineering (reframed: model instrumentation)
- [x] **Hooks and activation caching** — exercise: [[vault/05_llm_engineering/exercises/ex-01-hook-instrumentation]], proof: [[vault/05_llm_engineering/proofs/hook-intervention]]
- [x] **Deterministic inference for reproducible circuit analysis** — exercise: [[vault/05_llm_engineering/exercises/ex-02-activation-harvesting]], proof: [[vault/05_llm_engineering/proofs/determinism-necessity]]
- [x] **Activation harvesting at scale** — exercise: [[vault/05_llm_engineering/exercises/ex-02-activation-harvesting]], proof: [[vault/05_llm_engineering/proofs/activation-patching]]
- [x] **Dataset construction for circuit tasks** — exercise: [[vault/05_llm_engineering/exercises/ex-03-circuit-dataset]] — proof: [[vault/05_llm_engineering/proofs/intervention-validity]]
- [ ] RAG (light touch — retrieval as circuit analysis context)
- [ ] LoRA fine-tuning (light touch)

## Phase 6 — Production AI (reframed: reproducible research infra)
- [~] **Reproducibility harness: seeds, deterministic flags, pinned deps** — multi-seed
  runner + provenance manifests built 2026-08-02
  (`src/experiments/runner.py`, `src/results.py`); experiments 1 to 5 all run their seeds
  through `run_seeds`. Exercise: [[vault/06_production_ai/exercises/ex-02-results-manifest]]. Proof:
  [[vault/06_production_ai/proofs/reproducible-from-clean-clone]] (passed GREEN 2026-08-27,
  transcript committed). Still `[~]` by the rule above: no exercise or proof here is labelled
  `user` or `co`.
- [-] **Experiment tracking: W&B for loss curves and progress measures** — descoped 2026-09-08: no W&B credential ever worked; the run manifests are the record
- [~] **`make reproduce` for every experiment** — pre-existing target still works; new
  `make reproduce-multiseed` covers exp1/exp3/exp4; exp2 and exp5 take their seeds from their
  own targets.
- [~] **CI smoke tests** (fast per-experiment shape/gradient checks) — pre-existing pytest
  step; 2026-08-02 fixed a `python-version` mismatch (3.11 pinned vs. 3.12 resolved) and
  made the mypy step distinguish "reported errors" from "mypy crashed"; since
  2026-12-12 `mypy --strict` over `src/` is a blocking step.
- [-] **Feature dashboard deployment** (Hugging Face Spaces for SAE browser) — descoped 2026-10-11: a browsable dashboard is a product, and the science it would show is already in the manifests
- [ ] ML system design (minimal — design doc for the capstone pipeline)
- [x] **Reproducible job durability: checkpoint/resume survives a real process kill** — atomic
  checkpoint write + RNG-state capture in `save_training_checkpoint`/
  `load_training_checkpoint` (`src/experiments/exp1_induction_heads.py`), drilled 2026-08-07
  with a real `Stop-Process -Force` (not `Ctrl+C`) mid-run: resumed history and final model
  weights bit-identical to an uninterrupted reference. Exercise:
  [[vault/06_production_ai/exercises/ex-04-kill-drill]]. Proof:
  [[vault/06_production_ai/proofs/kill-drill-checkpoint-resume]] (30-epoch drill, not yet the full
  ~17-20h `--standard` scale — see the proof's own limitations).

## Research Skills (Mechanistic Interpretability)
- [~] **Induction head reproduction** — a head forms at standard scale (3 per
  seed, copy-offset mass 0.81, GPU, 3 seeds, re-measured 2026-11-17) and the causal
  interventions land on it, but the dissociation probe puts the copy on a
  **fixed offset**: on the periodic task the two mechanisms are the same
  function, so the head is a *prefix-copying* head. The content-based task
  that separates them (ADR-0033, issue #200, closed) ran on 3 seeds: the copy
  is content-based, but no head passes the frozen per-head rule and both
  verdicts are NEGATIVE (re-measured 2026-11-17). Stays `[~]`: the content
  circuit is not stable across seeds.
  <!-- manifest: results/induction_standard.json -->
- [x] **Grokking reproduction + Fourier reverse-engineering** — the primary
  flagship, **reproduced 2026-10-14**: val accuracy 0.9999 ± 0.0002 with a
  sparse Fourier circuit (k_energy_90 = 5.7 ± 1.2 of 56) on the Nanda
  protocol and on the historical repo protocol, GPU, 3 seeds each. The
  2026-08-11 NO-GROK label was an L1-mass metric artifact, retracted after the
  2026-10-08 audit.
  <!-- manifest: results/grokking_nanda_p113.json -->
- [x] **Toy Models of Superposition** — feature geometry, phase changes. Root cause of the
  flat/near-zero recovery found and fixed 2026-08-02 (no real bottleneck in the
  architecture, not the untied-weights hypothesis tested 2026-08-01): the phase transition
  now reproduces cleanly (10/20 → 20/20 features represented; three-seed sweep:
  10.00 ± 0.00 → 20.00 ± 0.00). See
  [[vault/05_llm_engineering/proofs/superposition-setup-validity]].
  <!-- manifest: results/exp3_superposition.json -->
  <!-- manifest: results/exp3_superposition_sweep.json -->
- [x] **Circuit discovery via activation + path patching** — find + causally validate
  (patch site and metric fixed 2026-08-01). The cascade ran end to end on Rung 1's
  own checkpoint: head ablation 0.5895 ± 0.1405, path patching 0.7052 ± 0.0411
  (GPU, 3 seeds). The head is a prefix-copying one, so this validates the
  *method* on a real head; an induction circuit needs the content-based run.
  <!-- manifest: results/exp4_standard.json -->
- [x] **Sparse autoencoder training** — feature dashboard; real-activation harvesting
  shipped 2026-08-02 (`--activations-from`, pre-encoder bias added). On Rung 1's
  checkpoint the real-activation dictionary is sparse (L0 3.7% of 512, FVE
  0.99998) but ~8× wider than the 64-dimensional residual stream, with 66% of
  its features never firing. The pre-registered sweep of ADR-0036 (three seeds, ADR-0038) finds a
  64-feature dictionary with 19% dead features, so the over-completeness was the cause —
  see [[portfolio/RESULTS]] Rung 5.
  <!-- manifest: results/exp5_real_activations.json -->
  <!-- manifest: results/exp5_sae_n64.json -->
- [x] **Attribution patching** — the one-pass estimate checked against exact activation patching on GPT-2 small, pre-registered (ADR-0040): `results/gpt2_atp.json`
- [-] **Automated circuit discovery (ACDC)** — Descoped 2026-08-01: the placeholder implementation simulated results with random draws instead of running ACDC; deleted.
- [x] **Instrumentation validated on a pretrained model (GPT-2 small)** — pure-PyTorch GPT-2 with parity to the reference, the shared detector ranks the two induction heads of the literature first and second of 144; the ablation stages failed (zero and mean ablation) and are reported as such, while one-hop path patching ranks the name movers first to third: `results/gpt2_small_stage2.json`
- [x] Mini-paper writing (LaTeX, citations, ablations, limitations) — `portfolio/paper/`
  is written from the manifests, with the retracted claims retracted in place.
  <!-- manifest: results/grokking_nanda_p113.json -->
  <!-- manifest: results/induction_standard.json -->

## Phase 7 — Capstone
- [x] From-scratch decoder-only transformer (the model to reverse-engineer) — `src/models/decoder_only_transformer.py` — exercise: [[vault/04_nlp_and_transformers/exercises/ex-01-transformer-from-scratch]]; proof: [[vault/04_nlp_and_transformers/proofs/attention-rope-and-the-cache]]
- [x] Grokking experiment end-to-end (training + analysis + figures) — reproduced on GPU (3 seeds, both protocols); the CPU-bound P=113 run is no longer the flagship
  <!-- manifest: results/grokking_nanda_p113.json -->
- [x] At least one circuit verification (activation patching on the capstone model) — exp4, end to end on Rung 1's own checkpoint
  <!-- manifest: results/exp4_standard.json -->
- [~] SAE feature dashboard (browsable artifact) — the real-activation path exists and is sparse (L0 3.7%), but the dictionary is ~8× too wide with 66% dead features; the browsable artifact itself is descoped
  <!-- manifest: results/exp5_real_activations.json -->
- [x] Mini-paper with all ablations and primary-literature citations — `portfolio/paper/main.tex`, written from the manifests
  <!-- manifest: results/grokking_nanda_p113.json -->

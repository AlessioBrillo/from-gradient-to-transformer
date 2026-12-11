---
title: "Rung 5: SAE Feature Dashboard"
description: "Sparse Autoencoder feature extraction on synthetic and real model activations"
tags: [sae, sparse-autoencoder, feature-extraction, mechanistic-interpretability]
phase: 1
rung: 5
---

**Problem**: Extract interpretable features from trained transformer activations using Sparse Autoencoders (SAEs). The interactive dashboard was descoped (see the descope register); the static figures below are what ships.

**Methodology**:
- Train SAE on activations from trained models (synthetic + real)
- Harvest real activations from the `ln_final` hook (residual stream) via `--activations-from`
- SAE architecture: encoder + ReLU + decoder with pre-encoder bias (`x - b_dec`, Bricken et al.) and unit-norm constraint
- Metrics: Fraction of Variance Explained (FVE), L0 sparsity, dead features (fixed 1e-4 threshold)

**Key Result**:
<!-- manifest: results/exp5_sae_dashboard.json -->
<!-- manifest: results/exp5_real_activations.json -->
Synthetic baseline (manifest-backed): FVE 0.9749, L0 96.6/512, 39/512 dead. On the real residual stream of Rung 1's confirmed-head checkpoint (`results/exp5_real_activations.json`, re-measured 2026-11-17): FVE 0.99998, L0 19.0/512 (3.7% active), but 66% of the features never fire. The dictionary is sparse and about eight times wider than the 64-dimensional stream it covers: the size, not the sparsity, is the open question. An older run on an undertrained checkpoint read dense (53% active); that was a statement about the model, not the SAE.

**Figures**:
![Sparsity Tradeoff](../../figures/exp5_sparsity_tradeoff.png) <!-- manifest: results/exp5_sae_dashboard.json -->
![Feature Histogram](../../figures/exp5_feature_histogram.png) <!-- manifest: results/exp5_sae_dashboard.json -->
Real-activation figures: `portfolio/figures/exp5_*_real.png`, regenerated from the 2026-11-17 manifest.

**Reproduce**: `uv run python -m src.experiments.exp5_sae_dashboard --quick` (smoke test, synthetic).

**Limitations**:
- Real activations are sparse (L0 3.7% of 512) but 66% of the dictionary never fires. The ADR-0036 sweep shows the dead rate falling with the dictionary: 18.8% at 64 features (pass), 30.5% at 128 and 53.9% at 256 (fail) on seed 42, with the same verdicts on seeds 43 and 44 (ADR-0038); on the checkpoints of two other models the 64-feature dictionary passes on one (1.6% dead) and fails on the other (32.8% dead), so the size that works depends on the model (ADR-0041)
- The source checkpoint's head is a prefix-copying head, so the features are not evidence of an induction circuit
- No browsable dashboard (descoped)

**Links**:
- [RESULTS](../../RESULTS.md) — per-rung numbers; [LEDGER](../../LEDGER.md) — the audits
- [research-plan](../../../07_capstone/research-plan.md) — where this rung sits in the experiment ladder
- [trees-ensembles-pca](../../../02_classical_ml/proofs/trees-ensembles-pca.md) — PCA as the conceptual ancestor of SAEs

**Next Steps**:
- More SAE seeds for the two other source models of ADR-0041 (one each), and the 512 reference on them
- SAE on the capstone model at multiple checkpoints

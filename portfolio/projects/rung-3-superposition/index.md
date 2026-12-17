---
title: "Rung 3: Superposition & Feature Geometry"
description: "Train toy autoencoders to study superposition — how models represent more features than dimensions"
tags: [superposition, autoencoder, feature-geometry, mechanistic-interpretability]
phase: 1
rung: 3
---

**Problem**: Study superposition — how neural networks represent more features than they have dimensions. Train toy autoencoders on synthetic data with known ground-truth feature geometry to validate interpretability methods.

**Methodology**:
- Generate synthetic data with sparse features (varying sparsity, importance decay)
- Train toy autoencoders with a real bottleneck (n_dimensions < n_features)
- Measure feature recovery: dimensionality, angular separation (pentagon geometry)
- Falsification tests: dense regime drops features, sparse regime represents all

**Key Result**:
<!-- manifest: results/exp3_superposition.json -->
<!-- manifest: results/exp3_superposition_sweep.json -->
Phase transition reproduced: 10.00 ± 0.00 of 20 features represented at sparsity 0.5, rising to 20.00 ± 0.00 by sparsity 0.05 (three seeds, `results/exp3_superposition_sweep.json`). In the five-into-two case a regular pentagon is the sparse-phase attractor: at sparsity 0.1 and below it appears on all three seeds (`results/exp3_pentagon.json`); in the dense regime it does not.
<!-- manifest: results/exp3_pentagon.json -->

**Figure**:
![Bar chart comparing the pentagon geometry of the learned solution with the target feature geometry](../../figures/exp3_pentagon_geometry.png) <!-- manifest: results/exp3_pentagon.json -->

*Pentagon geometry check: the learned representation matches the sparse-regime target.*

![Phase change in superposition: number of represented features against feature sparsity](../../figures/exp3_phase_change.png) <!-- manifest: results/exp3_superposition.json -->

*Phase change: dense features are packed into fewer dimensions, sparse features each get one.*

![Feature geometry plots across sparsity levels for the toy autoencoder](../../figures/exp3_feature_geometry.png) <!-- manifest: results/exp3_superposition.json -->

*Feature geometry across sparsity levels.*

**Reproduce**: `uv run python -m src.experiments.exp3_superposition --quick` (smoke test) or `make reproduce-exp3-geometry` for the pentagon check (about four hours on CPU).

**Limitations**:
- Synthetic data only — no real model activations yet
- Capacity limit at extreme sparsity (0.001): 16.33 ± 0.94 of 20 features represented over three seeds (RESULTS table); the level moves with the seed
- Pentagon geometry is a property of the *sparse phase*, not universal

**Links**:
- [RESULTS](../../RESULTS.md) — per-rung numbers; [LEDGER](../../LEDGER.md) — the audits
- [research-plan](../../../07_capstone/research-plan.md) — where this rung sits in the experiment ladder
- [superposition-setup-validity](../../../05_llm_engineering/proofs/superposition-setup-validity.md) — my root-cause reconstruction (the missing bottleneck)

**Next Steps**:
- SAE on real activations from confirmed induction head checkpoint (Rung 5)
- SAE on capstone model activations
- Scaling laws for dictionary size vs. feature recovery

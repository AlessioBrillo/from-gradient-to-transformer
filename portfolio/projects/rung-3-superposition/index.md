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

## Rung 3 — Toy Models of Superposition

<!-- manifest: results/exp3_superposition.json -->

**Question**: How do features organize in a toy ReLU autoencoder under varying sparsity?

**Status**: [x] Phase transition reproduced 2026-08-02, after finding the actual root
cause of the 2026-07-26/2026-08-01 flat-recovery observations: the architecture had no
real bottleneck (see Honesty Ledger and
[superposition-setup-validity](../../../05_llm_engineering/proofs/superposition-setup-validity.md)). Rewritten to the canonical
Elhage et al. setup; the transition reproduces on the first run, cleanly, with no tuning.

<!-- manifest: results/exp3_superposition_sweep.json -->

| Sparsity | Features represented (mean ± std over 3 seeds) | Mean dimensionality | Mean \|corr\| |
|----------|----------------------|----------------------|--------------|
| 0.500 | 10.00 ± 0.00 | 0.250 ± 0.000 | 0.299 ± 0.004 |
| 0.200 | 14.67 ± 0.47 | 0.250 ± 0.000 | 0.315 ± 0.005 |
| 0.100 | 18.33 ± 0.47 | 0.250 ± 0.000 | 0.337 ± 0.003 |
| 0.050 | 20.00 ± 0.00 | 0.250 ± 0.000 | 0.349 ± 0.000 |
| 0.020 | 20.00 ± 0.00 | 0.249 ± 0.000 | 0.350 ± 0.001 |
| 0.010 | 20.00 ± 0.00 | 0.249 ± 0.000 | 0.349 ± 0.002 |
| 0.005 | 20.00 ± 0.00 | 0.249 ± 0.000 | 0.351 ± 0.001 |
| 0.002 | 18.00 ± 0.82 | 0.248 ± 0.000 | 0.346 ± 0.006 |
| 0.001 | 16.33 ± 0.94 | 0.248 ± 0.001 | 0.336 ± 0.006 |

**The sweep above had no manifest behind it (2026-11-11), and now it does.** The
2026-11-11 audit's number check found what the record had been hiding: the sweep path of
this experiment wrote figures and a stdout table and **never a record** — the only
tracked exp3 manifest was the multi-seed run at a single sparsity, so Rung 3's headline
table was the one public table in this ledger with no evidence behind it. `exp3` grew a
`--sweep-seeds` flag, the three-seed sweep ran on a clean tree
(`results/exp3_superposition_sweep.json`, 3 seeds x 9 sparsity levels), and the table
above is now **that manifest's numbers**, read back from it rather than from the
sweep's stdout.

**What the three-seed sweep changed, and what it did not.** The phase transition is
unchanged in shape: **10/20 at sparsity 0.5 rising to 20/20 by sparsity 0.05**, and
20/20 held down to sparsity 0.005. What the seed spread adds is the *tail*, which the
single-seed table could not show: at sparsity 0.002 the three seeds land at 19, 17, 18
of 20 (mean 18.00 ± 0.82) and at sparsity 0.001 at 17, 17, 15 (mean 16.33 ± 0.94).
The old table's single-seed "16 / 20" at sparsity 0.001 was one draw from that spread —
so the previously published "capacity limit at extreme sparsity" number is now a
**three-seed mean of 16.33 ± 0.94** rather than a single observation. The honest
statement of the limit is the mean ± spread, and the level at which the model stops
representing every feature moves with the seed.

**Re-measured after the seeding fix (2026-11-17).** The three-seed manifest at the
reference sparsity (`results/exp3_superposition.json`, 3 seeds, `single_sparsity=0.01`)
now records `n_represented` = 20.00 ± 0.00, and the sweep's 0.010 row is
20.00 ± 0.00: **the two code paths agree**, which is what the 2026-11-12 audit
said they would once the model was seeded before it was constructed. Before the fix the
single-sparsity manifest recorded 19.67 ± 0.47 (19, 20, 20) and the sweep 20.00 ± 0.00; both
are kept as `results/exp3_superposition_pre_seedfix.json` and
`results/exp3_superposition_sweep_pre_seedfix.json`, the record of what the old code
measured. The phase transition did not move: 10/20 at sparsity 0.5 and 20/20 from
sparsity 0.05 to 0.005. What moved is the tail, within its spread (see the table).

Expected (Elhage et al.): as sparsity decreases (features rarely co-active), interference
pressure drops and the model represents more features. **Observed: exactly this — 10/20 at
the densest setting rising to 20/20 by sparsity=0.05**, now measured over three seeds
rather than one. The old
flat/near-zero "recovery" numbers above the fix are struck through in
spirit, not deleted from this table's history: the root cause was that the model had no
actual compression to perform (the dataset pre-embedded features before the model saw
them), not a metric-scale issue, not a training-budget issue, and not the untied-weights
hypothesis tested 2026-08-01. `mean_dimensionality` sits close to `1/n_dimensions × n_avg`
across the sweep as expected for features sharing the bottleneck roughly evenly.

## Rung 3, small case — the pentagon geometry check

Re-run 2026-12-12, 5 features into 2 dimensions, seeds 0, 1, 2. At sparsity 0.1
and below all five features are represented on every seed and the five directions sit on a regular
pentagon: across seeds the smallest gap averages 71.1° to 71.4° and the largest 72.4° to 73.1°,
against an ideal of 72°. In the dense regime they do not: 3 of 5 features are represented at
sparsity 0.5, and at 0.2 the number varies between seeds, with a pentagon on one seed of three. The
equiangular geometry is the sparse-phase attractor. Figure:
`portfolio/figures/exp3_pentagon_geometry.png`.

The earlier version of this paragraph (2026-08-06) had no manifest and predated the seeding fix. Its
sparse-regime reading holds; its dense-regime reading ("4 of 5 represented at 0.2 to 0.5") does not.

<!-- manifest: results/exp3_pentagon.json -->

**Reference**: Elhage et al., "Toy Models of Superposition," Transformer Circuits Thread (Anthropic), 2022.

**Figures**: `portfolio/figures/exp3_feature_geometry.png`, `portfolio/figures/exp3_phase_change.png`

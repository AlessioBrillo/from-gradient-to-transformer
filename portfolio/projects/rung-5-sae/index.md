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
<!-- manifest: results/exp5_sae_n64_m1_r200.json -->
<!-- manifest: results/exp5_sae_n64_s43_m1_r200.json -->
<!-- manifest: results/exp5_sae_n64_s44_m1_r200.json -->
Synthetic baseline (manifest-backed): FVE 0.9749, L0 96.6/512, 39/512 dead. On the real residual stream of Rung 1's confirmed-head checkpoint (`results/exp5_real_activations.json`, re-measured 2026-11-17): FVE 0.99998, L0 19.0/512 (3.7% active), but 66% of the features never fire. The dictionary is sparse and about eight times wider than the 64-dimensional stream it covers: the size, not the sparsity, is the open question. An older run on an undertrained checkpoint read dense (53% active); that was a statement about the model, not the SAE.

**Figures**:
![Line plot of reconstruction error and active features across sparsity penalties for the synthetic SAE](../../figures/exp5_sparsity_tradeoff.png) <!-- manifest: results/exp5_sae_dashboard.json -->

*Sparsity tradeoff on synthetic activations: reconstruction error against the number of active features.*

![Histogram of SAE feature activation frequencies on synthetic activations](../../figures/exp5_feature_histogram.png) <!-- manifest: results/exp5_sae_dashboard.json -->

*Feature activation histogram for the synthetic SAE.*
Real-activation figures: `portfolio/figures/exp5_feature_histogram_real.png` and `portfolio/figures/exp5_sparsity_tradeoff_real.png`, regenerated from the 2026-11-17 manifest.

**Reproduce**: `uv run python -m src.experiments.exp5_sae_dashboard --quick` (smoke test, synthetic).

**Limitations**:
- Real activations are sparse (L0 3.7% of 512) but 66% of the dictionary never fires. The ADR-0036 sweep shows the dead rate falling with the dictionary: 18.8% at 64 features (pass), 30.5% at 128 and 53.9% at 256 (fail) on seed 42, with the same verdicts on seeds 43 and 44 (ADR-0038); on the checkpoints of two other models the 64-feature dictionary passes on one (1.6% dead) and fails on the other (32.8% dead), so without resampling the size that works depends on the model (ADR-0041)
- With dead-feature resampling (ADR-0043, pre-registered, PASS) the 64-feature dictionary passes on all three source models: on the one that failed, 12.5%, 7.8% and 6.2% dead on three SAE seeds. Size 64 only, one schedule
- The source checkpoint's head is a prefix-copying head, so the features are not evidence of an induction circuit
- No browsable dashboard (descoped)

**Links**:
- [RESULTS](../../RESULTS.md) — per-rung numbers; [LEDGER](../../LEDGER.md) — the audits
- [research-plan](../../../07_capstone/research-plan.md) — where this rung sits in the experiment ladder
- [trees-ensembles-pca](../../../02_classical_ml/proofs/trees-ensembles-pca.md) — PCA as the conceptual ancestor of SAEs

**Next Steps**:
- Resampling at 128, 256 and 512 features, and the 512 reference on the two other source models
- SAE on the capstone model at multiple checkpoints

## Rung 5 — Sparse Autoencoder Feature Dashboard

<!-- manifest: results/exp5_sae_dashboard.json -->

**Question**: Can I train an SAE on synthetic residual stream activations and extract interpretable features? Does it work on real activations, not just synthetic ones?

**Status**: [x] Synthetic baseline reproduces exactly. [x] Real-activation upgrade shipped
2026-08-02: `--activations-from` harvests genuine residual-stream activations from a
trained induction-heads checkpoint via a forward hook on `ln_final`, and the architecture
gained the pre-encoder bias (`x - b_dec`) it was missing — Bricken et al.'s actual SAE, not
an approximation of it. Dead-feature threshold fixed 2026-08-01 (see Honesty Ledger).
[x] **2026-10-20 — the real-activation run landed on a checkpoint with a confirmed
head**, which is the pending item this rung had been carrying: the SAE now sees a
*circuit-bearing* residual stream, and the picture changes qualitatively (below).

<!-- manifest: results/exp5_real_activations.json -->

| Metric | Synthetic (d_model=64, 8× dict, manifest 2026-08-13) | Real, old (d_model=32, from a 2000-step shakedown checkpoint — no tracked manifest, historical) | Real, **new** (d_model=64, from the standard-scale confirmed-head checkpoint, 2026-10-20, re-measured 2026-11-17) |
|--------|-------|-------|-------|
| Dictionary size | 512 | 256 | 512 |
| L0 sparsity | 96.60 / 512 (18.9%) | 136.25 / 256 (**53.2%**) | **19.01 / 512 (3.7%)** |
| Fraction of variance explained (FVE) | 0.9749 (97.5%) | 0.9997 (99.97%) | **0.99998** |
| Reconstruction MSE | 0.00101 | 0.1251 | 0.00054 |
| Dead features (fixed 1e-4 threshold) | 39 / 512 (7.6%) | 0 / 256 (0%) | **336 / 512 (65.6%)** |

**What changed, and why it matters.** The old real-activation row read *dense*: 53% of
the dictionary firing per input, with a reconstruction MSE an order of magnitude worse
than the synthetic baseline. This repository read that as "the residual stream of a
small, undertrained model has no sparse structure to find". The new run replaces the
model with the one Rung 1 actually trained (standard scale, 3000 epochs, confirmed head)
and the picture inverts: **L0 19.0 of 512 (3.7%)** with FVE 99.998% and an MSE of 0.0005.
The activations *are* sparse — but only once the model has a circuit to write into
them. The old "dense reconstruction" was a statement about an undertrained model, not
about the SAE.

**And the remaining weakness is the other one.** With 8× the dictionary, **66% of the
features never fire** — the dictionary is far larger than this residual stream needs.
That is a dictionary-size choice, not a property of the model, and it is the honest
"what did I add" reading of this rung: the sparsity gap is closed (53% → 3.7% L0), and
what is left is an oversized dictionary, not a missing mechanism.

**Read honestly, not as an unqualified win.** The *old* real-activation row
reconstructed better but far less sparsely than synthetic — 53% of the dictionary fired
per input versus 17% for synthetic — and this repository read that as "a 32-dimensional
residual stream from a small, undertrained model may simply not contain many genuinely
sparse, disentangled features". That was the "what did I add beyond the original?"
distinctiveness gate (`07_capstone/research-plan.md`) this rung was missing: a real
degradation in the metric that matters (sparsity, not just reconstruction) is a more
informative result than a second clean synthetic number would have been. The
2026-10-20 run answers that gate with the model the rung was waiting for: the sparsity
problem is **gone** (53% → 3.7% L0) and what remains is a dictionary 8× too large, not a
missing mechanism.

<!-- manifest: results/exp5_sae_n64.json -->
<!-- manifest: results/exp5_sae_n128.json -->
<!-- manifest: results/exp5_sae_n256.json -->

**Dictionary-size sweep (ADR-0036, run 2026-12-07): PASS at 64 features, FAIL at 128 and 256.**
The thresholds were frozen in [ADR-0036](../../../docs/adr/0036-sae-dictionary-size-sweep.md) before any
run: dead-feature rate at most 25%, FVE at least 0.99, L0 at most 32. Same checkpoint, activations,
loss, learning rate, epochs and SAE seed 42 as the 512 reference; only the dictionary size changes.
Each manifest was written from a clean clone (`git_dirty: false`).

| Dictionary | Features that never fire | Active per input (L0) | FVE | ADR-0036 |
|---|---|---|---|---|
| 64 | 12 / 64 (18.8%) | 13.37 | 0.99998 | **PASS** |
| 128 | 39 / 128 (30.5%) | 15.85 | 0.99998 | FAIL (dead rate) |
| 256 | 138 / 256 (53.9%) | 18.84 | 0.99998 | FAIL (dead rate) |
| 512 (reference) | 336 / 512 (65.6%) | 19.01 | 0.99998 | not re-run |

The dead-feature rate rises with the dictionary size at every step, while L0 barely moves (13 to
19), so the extra features of a wider dictionary are unused, not split. That supports the reading
that the 512 dictionary was too wide. Limits: **one source checkpoint**, and the 512 reference is a
single seed; the 64-feature dictionary is as wide as the 64-dimensional stream, so a pass says the
stream is described by few directions, not that it is in superposition; and nothing here says
the features are interpretable. Figure: `portfolio/figures/exp5_sae_sweep.png`.

![SAE dictionary-size sweep](../../figures/exp5_sae_sweep.png)

<!-- manifest: results/exp5_sae_n64_s43.json -->
<!-- manifest: results/exp5_sae_n64_s44.json -->
<!-- manifest: results/exp5_sae_n128_s43.json -->
<!-- manifest: results/exp5_sae_n128_s44.json -->
<!-- manifest: results/exp5_sae_n256_s43.json -->
<!-- manifest: results/exp5_sae_n256_s44.json -->

**Two more SAE seeds (ADR-0038, run 2026-12-08).** The table above is seed 42. Share of features
that never fire, per seed; the ADR-0036 criteria are applied to each seed on its own.

| Dictionary | Seed 42 | Seed 43 | Seed 44 | ADR-0038 |
|---|---|---|---|---|
| 64 | 18.8% | 17.2% | 14.1% | **robust PASS** (3/3) |
| 128 | 30.5% | 32.0% | 34.4% | FAIL (0/3) |
| 256 | 53.9% | 52.0% | 52.3% | FAIL (0/3) |

<!-- manifest: results/exp5_sae_n64_m1.json -->
<!-- manifest: results/exp5_sae_n128_m1.json -->
<!-- manifest: results/exp5_sae_n256_m1.json -->
<!-- manifest: results/exp5_sae_n64_m2.json -->
<!-- manifest: results/exp5_sae_n128_m2.json -->
<!-- manifest: results/exp5_sae_n256_m2.json -->

**Two more source models (ADR-0041, run 2026-12-11).** The same sweep on the checkpoints of model
seeds 1 and 2 of the same training run (SAE seed 42, one manifest per size and model, each from a
clean clone). Share of features that never fire; the ADR-0036 criteria are applied to each model
on its own.

| Dictionary | Model 0 (ADR-0036) | Model 1 | Model 2 | ADR-0041 |
|---|---|---|---|---|
| 64 | 18.8% | 32.8% | 1.6% | **checkpoint-dependent**: passes on 2 of 3 |
| 128 | 30.5% | 43.8% | 7.8% | **checkpoint-dependent**: passes on 1 of 3 |
| 256 | 53.9% | 56.6% | 32.8% | FAIL on 3 of 3 |

The dead-feature rate rises with the dictionary on every model, and L0 stays between 12 and 19, so
"the extra features go unused" holds each time. The size at which the dead share falls under a
quarter does not: on model 1 not even 64 features pass, so the sweep as a whole FAILs there, and on
model 2 128 features pass. The ADR-0038 reading "a 64-feature dictionary is robust" holds across SAE
seeds, not across source models, and is withdrawn. Limits: three models of one training run, one
task, one SAE seed for each new model; the 512 reference was not re-run on them.

## Rung 5, follow-up — dead-feature resampling (ADR-0043)

<!-- manifest: results/exp5_sae_n64.json -->
<!-- manifest: results/exp5_sae_n64_m1.json -->
<!-- manifest: results/exp5_sae_n64_s43_m1.json -->
<!-- manifest: results/exp5_sae_n64_s44_m1.json -->
<!-- manifest: results/exp5_sae_n64_m2.json -->
<!-- manifest: results/exp5_sae_n64_m1_r200.json -->
<!-- manifest: results/exp5_sae_n64_s43_m1_r200.json -->
<!-- manifest: results/exp5_sae_n64_s44_m1_r200.json -->
<!-- manifest: results/exp5_sae_n64_r200.json -->
<!-- manifest: results/exp5_sae_n64_m2_r200.json -->

Run 2026-12-12, pre-registered, **PASS**. The 64-feature
dictionary again, with dead features re-initialised after epochs 200, 400, 600 and 800 (Bricken et
al.). Share of features dead; the ADR-0036 ceiling is 25%.

| Source model, SAE seed | Without resampling | With resampling |
|---|---|---|
| 1, seed 42 | 32.8% | 12.5% |
| 1, seed 43 | 23.4% | 7.8% |
| 1, seed 44 | 26.6% | 6.2% |
| 0, seed 42 | 18.8% | 3.1% |
| 2, seed 42 | 1.6% | 1.6% |

With resampling every run passes all three criteria, so the failure on source model 1 was an SAE
training problem that resampling removes on this task. Without it, model 1 sits at the ceiling: it
passes on SAE seed 43 and fails on seeds 42 and 44, so the ADR-0041 verdict for that model depended
on the SAE seed as well. Limits: three models of one training run, one task, one resampling
schedule, size 64 only.

**Reference**: Bricken et al., "Towards Monosemanticity" (2023); Cunningham et al., "Sparse Autoencoders Find Highly Interpretable Features in Language Models," ICLR 2024.

**Figures**: `portfolio/figures/exp5_sparsity_tradeoff.png`,
`portfolio/figures/exp5_feature_histogram.png` (synthetic),
`portfolio/figures/exp5_sparsity_tradeoff_real.png`,
`portfolio/figures/exp5_feature_histogram_real.png` (real activations).

The real-activation figures were a recorded pending item until 2026-10-22:
they are regenerated from **the same checkpoint the tracked manifest names**
(the GPU run's `exp1_checkpoint_seed0.pt`, epoch 3000) with the manifest's
own configuration, and the re-run reproduces the manifest's numbers exactly
(L0 19.01/512, 336/512 dead, 65.6%). A figure that cannot be regenerated
from the evidence is a claim, not a figure.

## Behavioural fidelity and a PCA baseline (ADR-0045; both verdicts PASS)

Pre-registered in [ADR-0045](../../../docs/adr/0045-sae-loss-recovered-and-pca-baseline.md):
variance explained says nothing about whether the model still behaves the same when it reads the
reconstruction, and has no baseline. The 64-feature dictionary with dead-feature resampling
(ADR-0043) was retrained on each of the three source models, and the input of `ln_final` replaced by
the SAE reconstruction or by a PCA of the same size (components = the SAE's mean active features).
Loss recovered is `(CE_zero − CE) / (CE_zero − CE_clean)` on the predictable half of fresh sequences.

<!-- manifest: results/sae_fidelity.json -->

| Source model | SAE loss recovered | PCA loss recovered | PCA components |
|---|---|---|---|
| 0 | 0.997 | 0.535 | 15 |
| 1 | 0.999 | 0.343 | 13 |
| 2 | 1.000 | 0.831 | 16 |

**Both verdicts PASS.** The SAE recovers more than 0.95 of the loss on all three source models, and it
beats the PCA of the same size on all three, by 0.46, 0.66 and 0.17. Limits: one stream, one task,
one SAE seed, and PCA with k components spends k numbers per input against the SAE's k numbers plus
the choice of features. Passing says nothing about whether the features are interpretable.

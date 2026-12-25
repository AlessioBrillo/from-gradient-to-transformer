---
description: "How a toy autoencoder packs twenty features into five dimensions as they become rarer"
tags: [superposition, autoencoder, feature-geometry, mechanistic-interpretability]
phase: 1
rung: 3
---

# Rung 3: superposition

**Question.** A network with fewer dimensions than features can still represent them all if they are
rarely active together. How does that change as features become rarer? (Elhage et al. 2022)

**Answer: the transition reproduces.** Twenty features through a five-dimensional bottleneck, three
seeds. "Density" is the probability that a feature is active.

| Density | Features represented, of 20 |
|---|---|
| 0.500 | 10.00 ± 0.00 |
| 0.200 | 14.67 ± 0.47 |
| 0.100 | 18.33 ± 0.47 |
| 0.050 | 20.00 ± 0.00 |
| 0.020 | 20.00 ± 0.00 |
| 0.010 | 20.00 ± 0.00 |
| 0.005 | 20.00 ± 0.00 |
| 0.002 | 18.00 ± 0.82 |
| 0.001 | 16.33 ± 0.94 |

<!-- manifest: results/exp3_superposition_sweep.json -->
<!-- manifest: results/exp3_superposition.json -->

![Number of represented features against density](../../figures/exp3_phase_change.png)

*When features are common the model keeps half of them and drops the rest. When they are rare it keeps
all twenty and lets their directions overlap. At the rare end it loses a few again, and training longer
did not bring them back.*

## The pentagon

Five features in two dimensions should settle on a regular pentagon, with gaps of 72°. At density 0.1 and
below they do on every seed: the smallest gap averages 71.1° to 71.4° and the largest 72.4° to 73.1°. When
features are common they do not.

<!-- manifest: results/exp3_pentagon.json -->

![Learned feature directions for five features in two dimensions](../../figures/exp3_pentagon_geometry.png)

## The mistake worth knowing

The first version found no transition at any density. The data generator had already squeezed the features
into the small space before the model saw them, so there was nothing left to compress. The account is
[a proof in the vault](../../../vault/05_llm_engineering/proofs/superposition-setup-validity.md); the later
corrections (a table with no manifest, the seeding bug) are in the [Honesty Ledger](../../LEDGER.md).

## Limits

Synthetic features with a known answer. Nothing here is evidence of superposition in a trained
transformer.

**Reproduce:** `make reproduce-superposition`; `make reproduce-exp3-geometry` for the pentagon (about
four hours on CPU).

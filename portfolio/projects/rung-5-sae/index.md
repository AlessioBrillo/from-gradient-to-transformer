---
description: "What a dictionary learned on a real residual stream shows, and what it does not"
tags: [sae, sparse-autoencoder, feature-extraction, mechanistic-interpretability]
phase: 1
rung: 5
---

# Rung 5: sparse autoencoder

**Question.** Can a sparse dictionary describe the final residual stream of the Rung 1 model?

**Answer: it reconstructs it faithfully, once the dictionary is small or its dead features are
restarted.** The stream has 64 dimensions, so the 64-feature dictionary that works best is *not* wider than the
stream: this is no evidence of superposition.

## Most of a wide dictionary goes unused

Share of features that never fire. The rule, fixed in
[ADR-0036](../../../docs/adr/0036-sae-dictionary-size-sweep.md), allows 25%.

| Features | Model 0 | Model 1 | Model 2 |
|---|---|---|---|
| 64 | 18.8% | 32.8% | 1.6% |
| 128 | 30.5% | 43.8% | 7.8% |
| 256 | 53.9% | 56.6% | 32.8% |
| 512 | 65.6% | not run | not run |
| 64, dead features restarted | 3.1% | 12.5% | 1.6% |

<!-- manifest: results/exp5_sae_n64.json -->
<!-- manifest: results/exp5_sae_n128.json -->
<!-- manifest: results/exp5_sae_n256.json -->
<!-- manifest: results/exp5_sae_n64_m1.json -->
<!-- manifest: results/exp5_sae_n128_m1.json -->
<!-- manifest: results/exp5_sae_n256_m1.json -->
<!-- manifest: results/exp5_sae_n64_m2.json -->
<!-- manifest: results/exp5_sae_n128_m2.json -->
<!-- manifest: results/exp5_sae_n256_m2.json -->
<!-- manifest: results/exp5_real_activations.json -->
<!-- manifest: results/exp5_sae_n64_r200.json -->
<!-- manifest: results/exp5_sae_n64_m1_r200.json -->
<!-- manifest: results/exp5_sae_n64_m2_r200.json -->

![Dead features, active features and variance explained by dictionary size](../../figures/exp5_sae_sweep.png)

- The verdicts of model 0 held on two more SAE seeds
  ([ADR-0038](../../../docs/adr/0038-sae-sweep-seeds.md)), so I called 64 features "robust". On other
  source models it was not ([ADR-0041](../../../docs/adr/0041-sae-sweep-checkpoints.md)), and the word was
  withdrawn. **Repeating the wrong seed hides the variance that matters.**
- Restarting dead features ([ADR-0043](../../../docs/adr/0043-sae-dead-feature-resampling.md), **PASS**)
  removes the dependence at 64 features, also on two more SAE seeds of model 1.

<!-- manifest: results/exp5_sae_n64_s43.json -->
<!-- manifest: results/exp5_sae_n64_s44.json -->
<!-- manifest: results/exp5_sae_n128_s43.json -->
<!-- manifest: results/exp5_sae_n128_s44.json -->
<!-- manifest: results/exp5_sae_n256_s43.json -->
<!-- manifest: results/exp5_sae_n256_s44.json -->
<!-- manifest: results/exp5_sae_n64_s43_m1.json -->
<!-- manifest: results/exp5_sae_n64_s44_m1.json -->
<!-- manifest: results/exp5_sae_n64_s43_m1_r200.json -->
<!-- manifest: results/exp5_sae_n64_s44_m1_r200.json -->

## The model still works on the reconstruction

The final layer reads the reconstruction instead of the stream. "Loss recovered" is 1 for the untouched
model and 0 for an erased stream ([ADR-0045](../../../docs/adr/0045-sae-loss-recovered-and-pca-baseline.md),
both verdicts **PASS**).

| Source model | SAE, 64 features | PCA | PCA components |
|---|---|---|---|
| 0 | 0.997 | 0.535 | 15 |
| 1 | 0.995 | 0.343 | 13 |
| 2 | 1.000 | 0.831 | 16 |

<!-- manifest: results/sae_fidelity.json -->

The PCA has as many components as the SAE has features *active at once*, not as many as the dictionary
holds. Earlier pages called this "a PCA of the same size", which it is not: with all 64 components PCA
would be exact. The test says a different few directions per input beat the same few for every input.

## The features are not simple labels

Does a feature stand for a token or a position, the two things one can read off an input here? A feature counts
as explained when one of them accounts for half of its variance
([ADR-0049](../../../docs/adr/0049-sae-feature-interpretation.md), both verdicts **FAIL**).

| Source model | SAE features explained | PCA axes explained |
|---|---|---|
| 0 | 8.1% | 26.6% |
| 1 | 3.1% | 20.3% |
| 2 | 4.9% | 50.0% |

<!-- manifest: results/sae_features.json -->

Neither label works. But the list was wrong: this stream feeds the output, and the model copies.

## They follow what the model is about to write

[ADR-0055](../../../docs/adr/0055-sae-features-and-the-copied-token.md) adds the missing label, at the positions where the
next token can be predicted (**PASS**). Share of features, or axes, that follow each label:

| Source model | SAE: token to copy | SAE: current token | PCA: token to copy | PCA: current token |
|---|---|---|---|---|
| 0 | 82.8% | 0.0% | 70.3% | 23.4% |
| 1 | 98.0% | 0.0% | 68.8% | 23.4% |
| 2 | 92.1% | 0.0% | 50.0% | 42.2% |

<!-- manifest: results/sae_copied_token.json -->

A feature still cannot be read as one token: half of its activation is spread over 187 to 329 of them. With 64 features for
2048 tokens it could not be otherwise. **"Not nameable" was a statement about the list of names.**

## Limits

Three models of one training run, one stream, one synthetic task. The source model copies by position, so
its features are not evidence of an induction circuit. A synthetic baseline with known features also runs
<!-- manifest: results/exp5_sae_dashboard.json -->.

**Reproduce:** `make reproduce-sae` (synthetic), `make reproduce-sae-sweep`, `make reproduce-sae-fidelity`.
References: Bricken et al. 2023; Cunningham et al. 2024.

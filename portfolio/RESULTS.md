---
tags: [portfolio, results]
---

# Results — Headline Findings

> **Thesis**: interpretability measurements go wrong in a few recurring ways, and models small enough to retrain let you catch them.
>
> **Reading note**: the table and "What to trust right now" are the status; the detail is on each [rung page](projects/README.md).

All experiments are implemented in `src/experiments/`. Each has a `--quick` mode for fast
smoke tests (`make reproduce-quick`) and a full-scale mode (`make reproduce`).

---

## Summary

The current status of every rung, and what to trust in what order. The history of corrections is the
[Honesty Ledger](LEDGER.md), and the detail is on the rung pages.

<!-- status:begin -->

| Rung | Question | Verdict | Key result |
|---|---|---|---|
| [1 Copying, periodic task](projects/rung-1-induction-heads/index.md) | Which circuit copies a token when the distance is fixed? | **One that counts positions, not an induction head** | 3 heads per seed, causally used (ablation effect 0.59 [0.46–0.79]) |
| [1b Copying, no shortcut](projects/rung-1-induction-heads/index.md) | Which circuit copies a token when the distance varies? | **Pre-registered rules FAIL; the copy is by content** | Copy accuracy 0.999 [0.997–1.000], a fixed offset would reach 0.16. Two seeds relay the token through layer 1, one composes through the key |
| [1c Pythia-70m](projects/rung-1-induction-heads/index.md) | When does an induction head form in a model trained on text? | **PASS: by step 1000, and it is used** | Removing it costs 61% of the in-context gain at step 1000 and 13% at the end |
| [2 Grokking](projects/rung-2-grokking/index.md) | Does the sparse Fourier circuit of Nanda et al. appear? | **Reproduced** | 5.7 of 56 frequencies hold 90% of the energy; alone they give 99.3% accuracy, and without them 1.3% |
| [3 Superposition](projects/rung-3-superposition/index.md) | How do features share dimensions as they become rarer? | **Reproduced** | 10 of 20 features kept when they are common, 20 of 20 when they are rare |
| [4 Circuit patching](projects/rung-4-circuit-patching/index.md) | Do hand-written interventions agree on the head that matters? | **Yes, on Rung 1's head** | Path patching 0.71 [0.65–0.74] of the logit difference |
| [5 Sparse autoencoder](projects/rung-5-sae/index.md) | Does a sparse dictionary describe a real residual stream? | **Faithful at 64 features, mostly dead at 512** | Loss recovered 0.997 [0.995–1.000]; 66% of 512 features never fire. At most 8% of the features of the one that works stand for a token or a position |
| [6 Attribution patching](projects/rung-6-atp/index.md) | Does a one-pass estimate rank GPT-2's heads like exact patching? | **PASS** | Rank correlation 0.964 [0.952–0.971] at 2.3% of the cost |
| [7 GPT-2 small](projects/rung-7-gpt2-small/index.md) | Do the instruments work on a real pretrained model? | **Yes; the 4 removal rules FAIL** | Removing the heads that matter barely shows, because later heads compensate: 86% of the name movers' direct effect is hidden |
| [Capstone](../vault/07_capstone/execution-log.md) | Can one transformer learn addition and copying together? | **Yes, with enough weight decay (PASS)** | New equations right: 99.5% with weight decay 1.0, 17% with 0.1, where it memorizes. Removing the second task also cures it |

*Brackets are the minimum and maximum over the seeds in the manifest (three unless stated), not confidence intervals.*

<!-- manifest: results/grokking_progress_p113.json -->
<!-- manifest: results/gpt2_selfrepair.json -->
<!-- manifest: results/gpt2_selfrepair_adr0048.json -->
<!-- manifest: results/capstone_memorization.json -->
<!-- manifest: results/capstone_wd10_joint.json -->
<!-- manifest: results/capstone_wd01_solo.json -->
<!-- manifest: results/copy_channels.json -->
<!-- manifest: results/induction_standard.json -->
<!-- manifest: results/exp4_standard.json -->
<!-- manifest: results/induction_content.json -->
<!-- manifest: results/pythia_ablation.json -->
<!-- manifest: results/grokking_nanda_p113.json -->
<!-- manifest: results/grokking_key_frequencies.json -->
<!-- manifest: results/exp3_superposition_sweep.json -->
<!-- manifest: results/exp3_superposition.json -->
<!-- manifest: results/sae_fidelity.json -->
<!-- manifest: results/exp5_real_activations.json -->
<!-- manifest: results/sae_features.json -->
<!-- manifest: results/gpt2_atp.json -->
<!-- manifest: results/capstone_20k.json -->

<!-- status:end -->

## Detail per rung

Each page gives the question, the answer, the mistake worth knowing and the limits:

- [Rung 1](projects/rung-1-induction-heads/index.md)
- [Rung 2](projects/rung-2-grokking/index.md)
- [Rung 3](projects/rung-3-superposition/index.md)
- [Rung 4](projects/rung-4-circuit-patching/index.md)
- [Rung 5](projects/rung-5-sae/index.md)
- [Rung 6](projects/rung-6-atp/index.md)
- [Rung 7](projects/rung-7-gpt2-small/index.md)
- Capstone: [execution log](../vault/07_capstone/execution-log.md) and [what it taught](../vault/07_capstone/writeup.md)

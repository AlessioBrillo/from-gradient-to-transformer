---
tags: [portfolio, essay, grokking, mechanistic-interpretability]
published: 2026-10-16
status: verified
supersedes: portfolio/essay/grokking-dense-attractor.md (2026-09-18, "The Dense Attractor")
---

# The Sparse Circuit Was There All Along

> **Previously published** as "The Dense Attractor" (2026-09-18). That edition reported a NO-GROK
> verdict for modular addition (val 1.0, dense Fourier k₉₉ = 111/113) measured with an L1-mass
> Fourier metric. The 2026-10-08 audit falsified that metric: on a noisy-but-sparse embedding it
> calls the embedding dense. Re-reading the same embeddings with the post-audit **energy metric**
> shows the sparse Fourier circuit was present all along. This edition replaces the previous one.

## The 30-Second Summary

I built a decoder-only transformer from scratch, trained it on modular addition (a + b mod 113),
and reverse-engineered its learned algorithm via Fourier decomposition of the token embeddings.

**Result:** the model reaches **val accuracy 0.9999 ± 0.0002** on the Nanda-faithful protocol (GPU,
3 seeds) and **1.0000 ± 0.0000** on the repository's original protocol (GPU, 3 seeds). Its
embedding energy concentrates in **5.7 ± 1.2 of 56 frequencies** — the sparse Fourier circuit
Nanda et al. describe, on 3/3 seeds of both runs.

The original NO-GROK verdict was an artifact of the measurement, not a property of the model:
on the very same embeddings the L1-mass metric reads 109–110 of 113 frequencies as load-bearing,
while the energy metric reads 5.7–8.7 of 56. The mechanism was sparse all along; the classifier
was wrong.

## The Experiment

- **Task:** Modular addition a + b mod 113, 30% train / 70% validation split **by equation**
  (holding out random (a, b) pairs, not target classes)
- **Model:** 1-layer decoder-only transformer, d_model=128, d_mlp=512, n_heads=4
  (Nanda et al. 2023 configuration)
- **Training:** weight decay 1.0, cosine LR, checkpointing every 500 epochs
- **Seeds:** 0, 1, 2 (three independent runs)
- **Device:** GPU (Kaggle free tier, T4)

## Results

Two jobs, three seeds each. Job A uses the Nanda-faithful protocol (full-batch, 40,000 steps);
Job B re-runs the repository's original protocol (batch 512, 5,000 epochs) with the energy metric
added — the same configuration whose 2026-08 CPU run produced the dense reading under audit.

<!-- manifest: results/grokking_nanda_p113.json -->
<!-- manifest: results/grokking_repo_p113_energy.json -->

| Metric | Job A (Nanda protocol) | Job B (repo protocol) |
|---|---|---|
| Final val accuracy | 0.9999 ± 0.0002 | 1.0000 ± 0.0000 |
| Generalization epoch | 5919 ± 547 | 759 ± 140 |
| k_energy_90 (of 56) | **5.7 ± 1.2** | **8.7 ± 1.2** |
| Energy in top-5 frequencies | 0.875 ± 0.038 | 0.764 ± 0.074 |
| Sparse (energy criterion) | **3/3 seeds** | **3/3 seeds** |
| L1-mass k_99 (same embeddings) | 109–110/113 | 110/113 |

**Verdict: REPRODUCED.** The model implements the sparse Fourier circuit — a handful of key
frequencies — in both protocols, on all three seeds. The 2026-08-11 NO-GROK negative was an
artifact of the L1-mass classifier, which the 2026-10-08 audit had pinned as unable to
distinguish a clean sparse embedding from noise.

## Causal Confirmation: Frequency Ablation

> **Corrected 2026-12-23.** This section said that keeping the top 20 frequencies drops accuracy to chance.
> That was written for the retracted "dense" verdict and contradicts the published figure.

Keeping only the frequencies that hold 90% of the energy (4 to 7 of 56 on the Nanda protocol) leaves accuracy
between 0.98 and 1.00. Removing them drops it to between 0.01 and 0.02, about chance. On the repository's own
protocol the key frequencies are just as necessary and less sufficient (0.70 to 0.99).

<!-- manifest: results/grokking_key_frequencies.json -->

## The Metric Audit: What Went Wrong

The L1-mass k₉₉ metric sums the magnitude of every Fourier bin. Noise spreads across all bins,
so a clean 5-frequency embedding with 1% additive noise reads as dense (k₉₉ ≈ P). This failure
mode is pinned by
`tests/test_grokking.py::TestFourierEnergySparsity` and was demonstrated on the real embeddings
in the 2026-10-14 re-run.

The replacement metric — k_energy_90, the number of frequencies carrying 90% of the embedding
energy over the 2⌊P/2⌋ available frequencies — classifies both runs as sparse (5.7–8.7 of 56,
criterion: fewer than a quarter of the 56).

This is a methodological contribution: any replication of grokking via Fourier analysis should
report **energy-based sparsity alongside L1 mass**, and should treat an L1-only "dense" verdict
as suspect until re-read with the energy criterion.

## What This Means for Grokking

The canonical grokking story (Nanda et al. 2023): delayed generalization coincides with formation
of a sparse Fourier circuit (few frequencies). My results confirm that story *when measured with the
right criterion*: perfect generalization and the sparse circuit co-occur.

The decoupling claimed in the previous edition ("generalization without the sparse circuit")
does not hold — it was the classifier, not the phenomenon, that was decoupled from reality.

## Honest Negatives Are Still Contributions

Not everything in this line of work reversed:

- **P=59 positive control:** its NO-GROK label (k₉₉ = 58/59) was also read only through the L1
  metric, so it carried the same defect. Re-measured on 2026-10-19 with the energy metric
  (issue #196): **2 of 3 seeds sparse — MIXED**, not the SPARSE label a majority rule
  produces (k_energy_90 = 5, 8 and 7 of 29; the classification convention is knife-edge
  at 0.241 vs 0.276). A footnote now, not a second headline.
- **Capstone joint training:** with weight decay 0.1 the joint model memorizes addition (held-out accuracy 0.17).
  With 1.0 it learns both tasks (ADR-0050, 2026-12-23). Its induction accuracy, 0.503, is the ceiling of that task.

## Reproducibility

Every number in this post is backed by a committed run manifest:

- `results/grokking_nanda_p113.json` — Job A, Nanda protocol, P=113, 3 seeds, GPU
- `results/grokking_repo_p113_energy.json` — Job B, repo protocol, P=113, 3 seeds, GPU
- `results/exp2_grokking.json` — historical CPU run (same embeddings, re-read)

Verification: `uv run python -m src.results verify` → all claims check out.

## What's Next

- Extend energy-metric coverage to the capstone joint-training run
- A content-based induction task (repeats at *varying* distances): the periodic task
  admits a positional shortcut, and the dissociation probe — not a bigger model — is what
  shows it
- The protocol-ablation phase diagram (issue #168), descoped on 2026-11-20; no claim rests on it

## Links

- Results ledger: [RESULTS](../RESULTS.md)
- Honesty Ledger: [LEDGER](../LEDGER.md)
- Rung 2 project page: [Rung 2: Grokking Modular Addition](../projects/rung-2-grokking/index.md)
- Code: [src/experiments/exp2_grokking.py](https://github.com/AlessioBrillo/from-gradient-to-transformer/blob/main/src/experiments/exp2_grokking.py)
- Repository: [github.com/AlessioBrillo/from-gradient-to-transformer](https://github.com/AlessioBrillo/from-gradient-to-transformer)
- Live site: [alessiobrillo.github.io/from-gradient-to-transformer/](https://alessiobrillo.github.io/from-gradient-to-transformer/)

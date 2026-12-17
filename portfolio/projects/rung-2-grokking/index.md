---
description: "Train 1-layer transformer on modular addition and reverse-engineer the learned algorithm via Fourier analysis"
tags: [grokking, modular-addition, fourier-analysis, mechanistic-interpretability]
phase: 2
rung: 2
status: verified
---

# Rung 2: Grokking Modular Addition

**Status: [x] REPRODUCED 2026-10-14.** The 2026-08-11 NO-GROK verdict was an artifact of the
L1-mass Fourier metric, falsified by the 2026-10-08 audit. Re-reading the same embeddings with
the post-audit energy metric shows the sparse Fourier circuit was present all along. See the
[Honesty Ledger](../../LEDGER.md) for the full audit trail.

## Problem

Train a 1-layer transformer on modular addition (a + b mod P) and observe delayed generalization
(grokking). Reverse-engineer the learned algorithm via Fourier decomposition of embeddings: the
canonical solution implements addition via discrete Fourier transforms and trigonometric
identities.

## Methodology

- Train 1-layer transformer on modular addition with P=113, 30% train fraction
- Observe grokking: validation loss drops sharply after extended training
- Fourier decomposition of token embeddings reveals sparse frequency structure
- Frequency ablation confirms mechanism: ablating key frequencies destroys generalization

## Key Result

<!-- manifest: results/grokking_nanda_p113.json -->
<!-- manifest: results/grokking_repo_p113_energy.json -->

P=113 GPU 3-seed run, decided 2026-10-14: **REPRODUCED** — the sparse Fourier circuit is real.

| Run | Protocol | val accuracy | k_energy_90 (of 56) | Sparse (energy criterion) |
|---|---|---|---|---|
| Job A | Nanda-faithful, 40k full-batch steps × 3 seeds | 0.9999 ± 0.0002 | 5.7 ± 1.2 | 3/3 seeds |
| Job B | historical repo protocol × 3 seeds | 1.0000 ± 0.0000 | 8.7 ± 1.2 | 3/3 seeds |

On the same embeddings the old L1-mass k₉₉ reads 109–110/113 (dense) — that classifier is the
2026-08-11 NO-GROK artifact, now retracted. See
[grokking-dense-attractor](../../essay/grokking-dense-attractor.md) for the full reversal narrative.

## Figures

![Validation and training accuracy against training steps, showing grokking on modular addition](../../figures/exp2_grokking_curve.png) <!-- manifest: results/grokking_nanda_p113.json -->

*The grokking curve from the Nanda-protocol run: validation accuracy jumps to near-perfect only after training accuracy has saturated.*

![Heatmap of the Fourier frequencies learned in the embedding and unembedding weights](../../figures/exp2_fourier_weights.png) <!-- manifest: results/grokking_nanda_p113.json -->

*Fourier weights of the learned modular-addition solution: energy concentrates on a few frequencies.*

![Bar chart of validation accuracy after ablating individual Fourier frequencies](../../figures/exp2_frequency_ablation.png) <!-- manifest: results/grokking_nanda_p113.json -->

*Frequency ablation: removing the frequencies used by the circuit collapses accuracy.*

![Line plots of the restricted loss and excluded loss progress measures over training](../../figures/exp2_progress_measures.png) <!-- manifest: results/grokking_nanda_p113.json -->

*Progress measures during training: the restricted and excluded losses move as the circuit forms.*

> Note: the four `exp2_*` figures above were regenerated 2026-10-17 from the
> P=113 seed-0 GPU checkpoint of job A (`results/grokking_nanda_p113.json`);
> see `results/grokking_p113_gpu_reanalysis.json` for the re-analysis provenance.
> The embeddings match the earlier CPU-era rendering; the captions now use the
> sparse (energy) reading of the 2026-10-14 reversal. No re-run was needed: the
> GPU checkpoints are on disk under `results/remote/grokking-p113/`.
> The periodic dips after convergence in the curve are in the logged history
> itself (training loss rises in the same epochs): a training wobble whose
> cause was not analysed, not an evaluation artifact, and the final accuracy is
> unaffected.

## Reproduce

`uv run python -m src.experiments.exp2_grokking --quick` (smoke test); full P=113 via
`notebooks/kaggle_grokking_p113.ipynb` on GPU (the P=59 control config re-measures
the positive control; `notebooks/kaggle_phase_sweep.ipynb` is the phase-sweep notebook of issue #168).

## Limitations

- No sparse Fourier solution was ever produced under the L1-mass reading; the energy reading is
  the one that classifies the solution as sparse
- The P=59 positive control's NO-GROK label carried the same L1 metric defect. It was
  re-measured with the energy metric on 2026-10-19 (issue #196): 2 of 3 seeds sparse, a
  MIXED verdict, not a clean reproduction
- Small model (1-layer, d_model=128) — larger models may behave differently

## Links

- [RESULTS](../../RESULTS.md) — per-rung numbers; [LEDGER](../../LEDGER.md) — the audits
- [research-plan](../../../07_capstone/research-plan.md) — where this flagship sits in the experiment ladder
- [grokking-verdict-p113](../../../07_capstone/notes/grokking-verdict-p113.md) — full verdict analysis
- [grokking essay](../../essay/grokking-dense-attractor.md) - the reversal narrative

## Next Steps

- Extend energy-metric coverage to the capstone joint-training run (49 of 56 frequencies: dense under the energy metric)
- The protocol-ablation phase diagram (issue #168), descoped on 2026-11-20; it carries no claim

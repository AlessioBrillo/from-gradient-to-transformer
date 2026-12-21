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
the positive control).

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

## Rung 2 — Grokking Modular Addition (Primary Flagship — REPRODUCED 2026-10-14; the 2026-08-11 NO-GROK was a metric artifact)

<!-- manifest: results/grokking_nanda_p113.json -->
<!-- manifest: results/grokking_repo_p113_energy.json -->

> **2026-10-14 — verdict REVERSED.** The NO-GROK claim (2026-08-11) was measured with
> the L1-mass `k_99`, the exact classifier the 2026-10-08 audit falsified on a synthetic
> noisy-sparse embedding. Re-run on a GPU with the **Nanda-faithful protocol** (job A:
> 40k full-batch steps, 3 seeds) and with the **old repo protocol plus the energy
> metric** (job B: the exact historical config re-run), the model **does** form the
> sparse Fourier circuit: `energy_sparse = 1.0` on all three seeds of **both** runs,
> `k_energy_90 = 5.7 ± 1.2` of 56 frequencies holding 90% of the embedding energy.
> The mechanism was sparse all along; the classifier was wrong.

**Question**: Can I reproduce the grokking phase transition on modular addition (a+b mod P) and reverse-engineer the discrete Fourier transform algorithm the model learns?

**Status**: [x] **REPRODUCED** — the question is answered *yes*, on both protocols, on a
GPU, with the post-audit metric. The historical CPU run that produced the NO-GROK
verdict reached the same embeddings (its L1 `k_99 = 111/113` matches job B's `110/113`);
it measured them with the broken classifier. Nothing about the training or the model was
ever wrong — only the reading.

| Metric | Job A — Nanda protocol, P=113, 3 seeds (manifest) | Job B — repo protocol (historical config), P=113, 3 seeds (manifest) |
|--------|----------------------------------------------------|---------------------------------------------------------------------|
| Device / runtime | CUDA, torch 2.11.0+cu128 | CUDA, torch 2.11.0+cu128 |
| Steps | 40,000 full-batch × 3 seeds | 5,000 epochs (batch 512) × 3 seeds |
| Final val accuracy | **0.9999 ± 0.0002** | **1.0000 ± 0.0000** |
| Generalization epoch (val ≥ 0.9) | 5919 ± 547 (range 5151–6386) | 759 ± 140 (range 657–957) |
| **Frequencies for 90% of energy (k_energy_90)** | **5.7 ± 1.2 of 56** | **8.7 ± 1.2 of 56** |
| Energy in the top-5 frequencies | 0.875 ± 0.038 | 0.764 ± 0.074 |
| **Sparse (energy criterion)** | **yes — 3/3 seeds** | **yes — 3/3 seeds** |
| L1-mass k_99 on the same embeddings | 109–110 / 113 | 110 / 113 |
| Wall clock | ~1.5h GPU (Kaggle, resumable) | ~1h GPU (Kaggle, resumable) |

**The audit's prediction, confirmed on the real embeddings.** The 2026-10-08 audit
pinned that a clean 5-frequency embedding with 1% additive noise reads as dense under
the L1-mass `k_99`, because L1 mass is dominated by noise spread over every bin. Both
GPU runs carry that fingerprint: `k_99` (L1) says 109–110 of 113 frequencies while the
energy metric says 5.7–8.7 of 56 carry the signal. The dense label was the noise.

**What the historical work got right, and stays right**: the train/val split fix
(2026-07-26), the checkpoint/resume machinery, the multi-seed manifests, the frequency
ablation (keep 59/59 → 0.0000 — a causal result about the dense *reading* that now
re-reads as confirmation that the few real frequencies are load-bearing), and the
generalization-epoch progress measures.

**Verdict ledger**: ADR-0003 row 1's NO-GROK stamp (2026-08-11) is **retracted** by this
run. The reversal is recorded in the Honesty Ledger (2026-10-14) and in issue #167's
closure. Per the gate note's own contract, the capstone's Phase 7 gate answer changes
from the honest negative to the positive (see
[capstone-gate-honest-negative](../../../07_capstone/notes/capstone-gate-honest-negative.md),
superseded 2026-10-14).

**The P=59 positive control, re-measured (2026-10-19, issue #196)**: the probe
was re-run with the post-audit energy metric, on the **repo protocol** (not the
Nanda config the old note claimed) — `results/grokking_p59_repo_energy.json`,
3 seeds, CPU, 5000 epochs, batch 128:

<!-- manifest: results/grokking_p59_repo_energy.json -->

| Seed | val accuracy | k_energy_90 (of 29) | k_energy_90 / n_freq | energy_sparse |
|------|--------------|---------------------|----------------------|---------------|
| 42 | 1.0000 | 5 | 0.172 | ✅ sparse |
| 43 | 0.9918 | 8 | 0.276 | ❌ not sparse |
| 44 | 0.9988 | 7 | 0.241 | ✅ sparse |

**Verdict: MIXED (2 of 3 seeds sparse), not "sparse".** The classification is
knife-edge — the `is_sparse` convention is "90% of the energy in fewer than
25% of the frequencies", and seed 44 sits at 0.241 while seed 43 sits at
0.276 — so the honest reading is "2/3, with one seed's solution slightly
denser", not the "SPARSE" label the first reading of this probe carried. No
re-run was attempted to move the label: re-running a seed until it agrees is
selection, not measurement. The probe's role (a cheap positive control for the
recipe) is served by P=113, which is 3/3 on both protocols; P=59 is kept here
as a footnote with its per-seed numbers.

**Descoped**: the protocol-ablation phase diagram (issue #168) was designed to start from
the Nanda-faithful setup, with its taxonomy clarified before the first cell; it was
descoped on 2026-11-20 (see the Descoped section below).

**Reference**: Nanda et al., "Progress Measures for Grokking via Mechanistic Interpretability," ICLR 2023 (oral).

**Figures**: `portfolio/figures/exp2_grokking_curve.png`,
`portfolio/figures/exp2_fourier_weights.png`,
`portfolio/figures/exp2_frequency_ablation.png`,
`portfolio/figures/exp2_progress_measures.png` — regenerated 2026-10-17 from the
P=113 seed-0 GPU checkpoint of job A (`results/grokking_nanda_p113.json`;
re-analysis provenance: `results/grokking_p113_gpu_reanalysis.json`). The
embeddings are identical to the earlier CPU-era rendering; the *dense*
captions/labels that predated the 2026-10-14 reversal have been corrected to the
sparse (energy) reading below. The GPU checkpoints are on disk
(`results/remote/grokking-p113/output2/repo/checkpoints/nanda/`), so no re-run
was needed — only a re-analysis.

## Descoped — Solution-Regime Phase Diagram (protocol ablation, descoped 2026-11-20)

**Status**: [-] Descoped; no claim. It was no longer *blocked* after 2026-10-14. The 2026-10-08 audit removed
the earlier draft (a 100-epoch test manifest, empty aggregate, models that had not
generalized) and asked for the audit to run first. It has: the Nanda-faithful
positive control grokked with a sparse Fourier circuit (Rung 2 above), so the
question "where is the boundary between the sparse circuit and its absence across
protocol deviations?" is now answerable by a sweep instead of speculation. The
sweep runner is refactored and tested (delegates to exp2's own protocol code,
budgets in optimizer steps, records the energy metric); the run itself
(issue #168) is one command on the free GPU tier. No numbers are cited here
until that sweep's manifests land.

**Moved to v1.1 on 2026-10-19, descoped on 2026-11-20.** The sweep is ten cells × three seeds × 20k
full-batch steps at P=113 — one to two weeks of the free GPU quota — while the
v1.0 milestone's one open issue (#169, the standard-scale induction run and the
head validation it unlocks) is still open. The run is therefore scheduled
*after* #169, not instead of it: the boundary question is worth a milestone of
its own, and spending the quota on it first would have delayed the rung that
the milestone is about. Issue #168 was reopened and moved to the v1.1
milestone for that reason.

**Update 2026-11-20.** #169 is closed and v1.0, v1.1 and v2.0.0 have shipped, but the
sweep never ran and was **descoped** (issue #168 closed as not planned): it still costs one to two weeks of the
free GPU quota, and no claim in this repository depends on it. Until its manifests
land, no phase-diagram number appears anywhere in the record.

**Pre-registered taxonomy, clarified before any cell ran** (2026-10-19): the
runner used to compare the aggregate mean against 0.5 — a *majority* rule —
while the configuration file's comment said "3/3 seeds", and the disagreement
was invisible because no cell had ever been executed. The reading that will be
applied is the explicit one:

| Label | Meaning |
|---|---|
| **SPARSE** | every seed sparse (3/3) — the same bar the P=113 positive control clears |
| **MIXED** | 1 or 2 of 3 seeds sparse: a *boundary* cell, reported as such and never folded into SPARSE |
| **DENSE** | no seed sparse (0/3) |

The per-seed count (k/3) and the per-seed `k_energy_90` are reported next to
every cell, so no reader has to infer them from an aggregate.

## Restricted and excluded loss during grokking (ADR-0044; FAIL)

Pre-registered in [ADR-0044](../../../docs/adr/0044-grokking-restricted-excluded-loss.md): does the
key-frequency circuit contribute before validation accuracy jumps? Three seeds of the Nanda protocol
at P=113, retrained on CPU for 15000 epochs with the logits on all inputs measured every 100 epochs
(the committed checkpoints hold only the final model).

**Verdict: FAIL.** No seed passes. The first criterion, that the restricted loss halves strictly
before the validation loss does (each against its own value at the end of memorization), fails on all
three seeds, where the restricted loss trails by 300 to 900 epochs. The second, that the excluded
loss is at least 10 times the training loss before half of the generalisation epoch, holds on one
seed of three.

<!-- manifest: results/grokking_progress_p113.json -->

| Seed | Validation accuracy 0.99 at epoch | Restricted loss halves at | Validation loss halves at | Excluded loss over training loss | Passes |
|---|---|---|---|---|---|
| 0 | 5400 | 4100 | 3200 | 2.65 | no |
| 1 | 9100 | 4100 | 3600 | 40.10 | no |
| 2 | 6900 | 4800 | 4500 | 2.06 | no |

![Train, validation, restricted and excluded loss of seed 0](../../figures/exp2_restricted_excluded.png)

What the figure shows, without a criterion: on seed 0 the excluded loss rises while the restricted
loss is still high and then falls to the training loss at about epoch 5000, as in the three phases
Nanda et al. describe. The pre-registered rule does not measure that: it compares when each curve
reaches half of its own value at the end of memorization, and the validation loss starts so high
that it passes half first. A rule that asks the question the figure suggests would be a new ADR; this
one stands as written. Key frequencies are the strongest embedding frequencies of the final model,
so the restricted loss is defined with hindsight. The logits of each snapshot were stored in half
precision; the verdict does not depend on it (the loss gaps of 300 to 900 epochs are measured at
losses between 1 and 10, and the excluded-to-training ratios of 2.65, 40.1 and 2.06 sit well away
from the threshold of 10), but the late-training training loss is only approximate.

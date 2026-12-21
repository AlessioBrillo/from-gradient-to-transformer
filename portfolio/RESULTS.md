---
tags: [portfolio, results]
---

# Results — Headline Findings

> **Thesis**: I build a decoder-only transformer from scratch, then reverse-engineer the algorithms it learns — grokking modular addition with Fourier decomposition, induction heads, circuit verification via activation and path patching, and sparse autoencoder feature extraction.
>
> **Reading note**: the table and "What to trust right now" are the status; the detail is on each [rung page](projects/README.md).

All experiments are implemented in `src/experiments/`. Each has a `--quick` mode for fast
smoke tests (`make reproduce-quick`) and a full-scale mode (`make reproduce`).

---

## Summary

The current status of every rung, and what to trust in what order. The audit trail
that explains how each number came to be this one (sixteen audits, each with what
was wrong and what changed) is the [Honesty Ledger](#honesty-ledger) below; the
per-rung detail is on the rung pages linked at the end.

<!-- status:begin -->

| Rung | Question | Verdict | Key result |
|---|---|---|---|
| [1 Prefix copying](projects/rung-1-induction-heads/index.md) | Do copying heads form in a 2-layer attention-only model? | **Yes, fixed-offset** | 3 heads per seed; copy-offset mass 0.81 [0.76–0.91], ablation effect 0.59 [0.46–0.79], path-patch effect 0.71 [0.65–0.74]. The copy follows the **fixed offset**: prefix-copying heads, not induction heads. Fixed batches memorize (0.46% against 53.5% validation accuracy with fresh batches) |
| [1b Content-based copying](../docs/adr/0033-content-based-induction-task.md) | Does the copy become content-based when the positional shortcut is removed? | **Both pre-registered verdicts NEGATIVE** | Behaviour: yes (copy accuracy 0.9986 [0.9968–0.9997] against a 0.159 [0.155–0.165] fixed-offset baseline). The circuit differs between seeds and the pre-registered per-head rule confirms **no** head |
| [1c Formation in Pythia-70m](projects/rung-1-induction-heads/index.md) ([ADR-0037](../docs/adr/0037-pythia-induction-formation.md)) | When does an induction head appear in training, and does it match by content? | **Both pre-registered verdicts pass** | Between steps 512 and 1000, and by content from the start. **Causally used**: mean-ablating that head removes 61% of the in-context gain at step 1000 and 13% at the end of training, above random heads (ADR-0039); one training run |
| [2 Grokking ★](projects/rung-2-grokking/index.md) | Does the sparse Fourier circuit of Nanda et al. appear? | **Reproduced** | Validation accuracy 0.9999 [0.9997–1.0000], embedding energy in 5.7 [4.0–7.0] of 56 frequencies; 3/3 seeds sparse. The restricted-loss progress measure (ADR-0044) did not meet its pre-registered rule |
| [3 Superposition](projects/rung-3-superposition/index.md) | How do features pack into fewer dimensions as sparsity changes? | **Phase transition reproduced** | 10/20 features represented when features are dense, 20/20 when they are sparse |
| [4 Circuit patching](projects/rung-4-circuit-patching/index.md) | Can a circuit be validated causally, end to end? | **Yes, end to end** | On Rung 1's own checkpoint: head ablation 0.5895 [0.4638–0.7856], path patching 0.7052 [0.6479–0.7421] |
| [5 Sparse autoencoder](projects/rung-5-sae/index.md) | Can a dictionary recover features from a real residual stream? | **Partly: sparse, but most features dead** | 3.7% of 512 features active, 66% never fire. Pre-registered sweep (ADR-0036): a 64-feature dictionary passes (19% dead), 128 and 256 fail (30%, 54%), with the same verdicts on three SAE seeds. On two other source models (ADR-0041) 64 passes on one and fails on the other; dead-feature resampling (ADR-0043) passes on all three. Loss recovered 0.999 [0.997–1.000] against 0.57 [0.34–0.83] for a PCA of the same size (ADR-0045) |
| [6 Attribution patching](projects/rung-6-atp/index.md) | Does a one-pass first-order estimate rank GPT-2's heads like exact patching? | **Yes** (pre-registered, ADR-0040) | Spearman 0.964 [0.952–0.971] over 144 heads, 2 of 3 name movers in its top 10, at 2.3% of the cost. Not ACDC: no edges, no pruning; one model, one task |
| [7 GPT-2 small](projects/rung-7-gpt2-small/index.md) | Do the same instruments work on a real pretrained model? | **Instruments validated; ablation did not reproduce** | Match the Hugging Face reference; the two literature induction heads rank 1 and 2 of 144. Under zero or mean ablation, 4 of 8 pre-registered stages failed (ADR-0034, ADR-0035). One-hop path patching ranks the three name movers first to third. A self-repair check (ADR-0046) failed as written: its statistic has the wrong sign |
| [Capstone: joint training](../07_capstone/execution-log.md) | Does one decoder-only transformer learn both tasks at once? | **No: it memorizes modular addition and does not generalize** | After 20000 steps accuracy on the modular training equations is 1.00 and on held-out ones 0.17 [0.15–0.21]; induction accuracy is 0.5034 [0.5032–0.5036]. The same modular task alone groks (Rung 2); ADR-0047 |

<!-- manifest: results/grokking_progress_p113.json -->
<!-- manifest: results/gpt2_selfrepair.json -->
<!-- manifest: results/capstone_memorization.json -->
<!-- manifest: results/induction_standard.json -->
<!-- manifest: results/exp4_standard.json -->
<!-- manifest: results/exp1_induction_fixed_batches.json -->
<!-- manifest: results/exp1_induction_fresh_batches.json -->
<!-- manifest: results/induction_content.json -->
<!-- manifest: results/pythia_formation.json -->
<!-- manifest: results/pythia_ablation.json -->
<!-- manifest: results/grokking_nanda_p113.json -->
<!-- manifest: results/exp3_superposition_sweep.json -->
<!-- manifest: results/exp3_superposition.json -->
<!-- manifest: results/exp5_real_activations.json -->
<!-- manifest: results/exp5_sae_n64.json -->
<!-- manifest: results/exp5_sae_n128.json -->
<!-- manifest: results/exp5_sae_n256.json -->
<!-- manifest: results/sae_fidelity.json -->
<!-- manifest: results/gpt2_atp.json -->
<!-- manifest: results/gpt2_small_stage2.json -->
<!-- manifest: results/capstone_20k.json -->

<!-- status:end -->

Rung 6 as first planned (ACDC) was a simulated placeholder and was deleted on 2026-08-01.

**What to trust right now, in order**: (1) Rung 2's sparse-circuit reproduction —
GPU, 3 seeds, both protocols, post-audit energy metric, manifests pinned with
provenance; the checkpoints are on disk
(`results/remote/grokking-p113/output2/repo/checkpoints/nanda/`) and the four
`exp2_*` figures were regenerated from them 2026-10-17. (2) Rung 1's
prefix-copying head — GPU, 3 seeds, standard scale, 3000 epochs, with the
causal interventions (ablation 0.59, path patching 0.71, re-measured after the seeding fix) and the dissociation
probe that says the copy is positional rather than content-based; the
detector behind it is planted-tested, and the previous "0 / 8" was a detector
artifact. (3) Rung 3's phase
transition — reproduced cleanly, root cause understood, multi-seed manifest
backs it. (4) Rung 5's real-activation SAE on the confirmed-head checkpoint:
L0 3.7% with FVE 99.998% — the old "dense reconstruction" was a statement
about the old undertrained model, and what remains is a dictionary 8× too
large. (5) Rung 1's
fixed-vs-fresh comparison — a real, large, matched effect, though at a scale still
well below standard. (6) Rung 4's quick multi-seed re-run — activation patching
runs cleanly; the standard-scale cascade above is the current number. The
protocol-ablation phase diagram (issue #168) never ran and was descoped on 2026-11-20.

---

## Honesty Ledger

The audit trail (sixteen audits, newest first) is in [LEDGER](LEDGER.md). It stays a separate file so this page starts with results, not with corrections. Every retraction that changes a number quoted here is applied here too.

---

## Detail per rung

Every number above is expanded, with its caveats and every pre-registered stage, on the
rung page:

- [Rung 1](projects/rung-1-induction-heads/index.md)
- [Rung 2](projects/rung-2-grokking/index.md)
- [Rung 3](projects/rung-3-superposition/index.md)
- [Rung 4](projects/rung-4-circuit-patching/index.md)
- [Rung 5](projects/rung-5-sae/index.md)
- [Rung 6](projects/rung-6-atp/index.md)
- [Rung 7](projects/rung-7-gpt2-small/index.md)
- Capstone: [execution log](../07_capstone/execution-log.md) and [writeup](../07_capstone/writeup.md)

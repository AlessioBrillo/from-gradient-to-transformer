---
tags: [phase/7, capstone, execution/log, state/review]
created: 2026-09-01
updated: 2026-10-15
consumes: [ADR-0027, configs/capstone.yaml]
---

# Capstone Execution Log

Only runs that actually happened are recorded here.

## What was run

| Date | Run | Result | Evidence |
|------|-----|--------|----------|
| **2026-10-20** | **Rung 1 standard-scale run with the corrected detector (GPU, 3 seeds × 3000 epochs = 384k steps/seed)** | **A head forms on every seed** — 2.67 ± 0.47 per seed, all in the first layer, copy-offset mass 0.9451 ± 0.0013 against a previous-token control of 0.0458 ± 0.0072; the emergence run confirms it at epoch 100. But the dissociation probe reads content 0.0312 ± 0.0004 against period 0.6950 ± 0.0997: the copy follows a **fixed offset**, so it is a *prefix-copying* head, not an induction head | `results/induction_standard.json`, `results/induction_standard_emergence.json` (git_sha on the pushed ref, clean tree, device cuda) |
| **2026-10-20** | **The Rung 1 → 4 → 5 cascade on that same checkpoint** | **Activation patching + head ablation + path patching ran end to end on Rung 1's own model**: head ablation 0.4445 ± 0.0425, path patching 0.8215 ± 0.1255 of the answer-vs-counterfactual logit difference (3 seeds, checkpoint at epoch 3000). The first end-to-end path-patching result in this repository against a real head — a *prefix-copying* one | `results/exp4_standard.json` (device cpu) |
| **2026-10-20** | **SAE on the real activations of that checkpoint** | Reconstruction is essentially perfect (FVE 0.99998, MSE 0.0004) and the dictionary is **sparse** (L0 15.12/512 = 3.0% active) — but it is ~8× wider than the 64-dimensional residual stream it covers and **78.1% of its features never fire** | `results/exp5_real_activations.json` (1 seed, device cpu) |
| **2026-10-14** | **The planned 3-seed, 20,000-step capstone run (`configs/capstone.yaml`), on a Kaggle T4** | **The dissociation persists at full budget**: induction accuracy 0.5034 ± 0.0002, modular accuracy 0.1699 ± 0.0286 (vs 1.0 solo at P=113); Fourier k_99 = 97.4/113 (L1 reading), max K-comp 0.136 ± 0.027 | `results/capstone_20k.json` (git_sha 8243ec5, clean tree, device cuda, torch 2.11.0+cu128) |
| **2026-10-17** | **Post-audit energy re-analysis of the 3×20k checkpoints** (`scripts/capstone_energy_from_checkpoints.py`, no retraining) | **Fourier regime DENSE under the energy criterion**: k_energy_90 = 49.0 ± 0.0 of 56, energy_sparse = 0/3 seeds, frac_energy_top5 = 0.185 ± 0.013 — the capstone's joint solution is not a sparse Fourier circuit. | `results/capstone_20k_energy.json` (re-analysis of results/capstone_20k.json checkpoints, git tree dirty at analysis time) |
| **2026-12-21** | **Memorize or never fit (ADR-0047)**: modular accuracy at the 20 committed checkpoints of each seed | **PASS: the model memorizes.** Training accuracy 1.00 from step 2000, held-out 0.15 to 0.21 at 20000 (`results/capstone_memorization.json`) | [Ledger](../../portfolio/LEDGER.md) |
| **2026-12-23** | **Weight decay or interference (ADR-0050)**: three arms, 3 seeds × 20,000 steps, Kaggle GPU | **Both verdicts PASS.** With weight decay 1.0 the joint model learns both tasks: held-out addition 0.995, copying at its ceiling. Addition alone also generalizes at 0.1 | `results/capstone_wd10_joint.json`, `results/capstone_wd01_solo.json`, `results/capstone_wd10_solo.json` |
| 2026-09-07 | Shakedown, seed 0, 2,000 steps, joint modular + induction | Induction accuracy 0.5041; modular accuracy 0.0047 (chance) | [mp-88-shakedown-verdict](https://github.com/AlessioBrillo/from-gradient-to-transformer/blob/v3.5.0/archive/process/capstone-notes/mp-88-shakedown-verdict.md), `results/probe_capstone_shakedown.json` |
| 2026-09 | Retune probes, 500 steps per arm from scratch (control, vocab offset, curriculum reweight) | Uninformative: both tasks were still at chance in every arm. Reading corrected on 2026-12-23 | `results/probe_capstone_ab_*.json` |
| 2026-10-03 | SAE smoke check on the induction checkpoint | L0 about 250/512, max activation about 8.1; not an induction-circuit test | a script removed after v3.7.0, [RESULTS](../../portfolio/RESULTS.md) |

**Reading the 2026-10-14 run.** Induction accuracy 0.5034 is the ceiling of the task, not a plateau: only
the second half of each sequence can be predicted. This page called it "structural" and the solution
"stuck" until 2026-12-23. In that run modular addition is memorized (ADR-0047): held-out accuracy is above chance and far from the
solo run. The embedding is dense under the energy criterion (49 of 56 frequencies, 0 of 3 seeds sparse,
`results/capstone_20k_energy.json`).

**Reading the 2026-12-23 run.** The joint model that generalizes (0.995) is still dense by the energy criterion: 37 to
39 of 56 frequencies, 0 of 3 seeds sparse (`results/capstone_wd10_joint.json`). This is not comparable with Rung 2 as
it stands, because the two tasks share token ids. Whether a few frequencies carry the addition is untested.

The SAE smoke check used a local `sae_model.pt` (d_model=32, 512 features) that
`exp5_sae_dashboard.py` does not write, and was observed on the author's machine only, so it is
not CI-reproducible.

## What is pending

- Weights & Biases was never connected (no credentials); see
  [mp-90-wandb-gpu-close](https://github.com/AlessioBrillo/from-gradient-to-transformer/blob/v3.5.0/archive/process/capstone-notes/mp-90-wandb-gpu-close.md). The 20k run is recorded
  manifest-only, which the manifests make reproducible.
- exp6 gaining the energy metric (so the capstone's Fourier reading is not
  hostage to the falsified L1 classifier) — done 2026-10-17; the 20k run reads
  dense under the energy criterion (see the table above and
  `results/capstone_20k_energy.json`).
- **Done: the content-based induction run** (issue #200, closed). Task, thresholds,
  budget and decision rule were pre-registered in
  [variable-distance-induction-preregistration](notes/variable-distance-induction-preregistration.md)
  (ADR-0033); the run (2026-11-09) was repeated after the seeding fix
  (2026-11-17): both verdicts NEGATIVE on 3/3 seeds. See
  [[portfolio/RESULTS]].
- **The phase-diagram protocol ablation** (issue #168) was descoped on
  2026-11-20: ten pre-registered cells, `configs/phase_diagram_ablation.yaml`,
  `make remote-run-sweep` (code removed after v3.5.0; see that tag).

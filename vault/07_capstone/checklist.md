---
tags: [type/moc, phase/7, state/review]
---

# Checklist — Phase 7 · Capstone: Train + Reverse-Engineer

Operational subset of the [[vault/00_meta/02_skill-tree|skill tree]]. Check an item only with an exercise **+** linked proof. Detailed items: [[vault/00_meta/01_roadmap]].

The capstone question (roadmap, Phase 7 gate): *"How does your transformer implement modular addition?" Explain the Fourier algorithm, show the progress measures, and demonstrate a causal ablation that confirms the mechanism.*

## Phase gate
- [x] **Gate passed.** The model adds with a sparse Fourier circuit: the key frequencies alone are nearly enough on the Nanda protocol, and without them accuracy is at chance. Evidence: [Rung 2](../../portfolio/projects/rung-2-grokking/index.md) (`results/grokking_nanda_p113.json`, `results/grokking_key_frequencies.json`)

## Train + reverse-engineer
- [x] **From-scratch decoder-only transformer** — `src/models/decoder_only_transformer.py` (RMSNorm + RoPE + causal MHA + KV cache), unit-tested
  - Exercise: [[vault/04_nlp_and_transformers/exercises/ex-01-transformer-from-scratch|Transformer From Scratch]]
  - Proof: [[vault/04_nlp_and_transformers/proofs/circuit-analysis-complete|Circuit Analysis Complete]]
- [x] **Joint training pipeline with full instrumentation** — `src/experiments/exp6_capstone.py`: hooks, Fourier decomposition, K-composition, activation patching, checkpoint/resume (bit-identical, kill-drill validated)
  - Evidence: [MP-88 shakedown verdict](https://github.com/AlessioBrillo/from-gradient-to-transformer/blob/v3.5.0/archive/process/capstone-notes/mp-88-shakedown-verdict.md) (induction 0.5041 vs modular 0.0047 — the joint-training dissociation)
- [x] **Progress measures** (Nanda et al.): Fourier sparsity, excluded loss, k₉₀/k₉₉, generalization epoch — plus the post-audit energy metric in exp2 (`results/grokking_nanda_p113.json`)
  - Evidence: [Rung 2](../../portfolio/projects/rung-2-grokking/index.md)
- [x] **Causal ablations that confirm the mechanism**: frequency ablation (`src/experiments/exp2_frequency.py`) and neuron-vs-Fourier ablation (`neuron_ablation.py`, removed after tag `v3.8.0`)
  - Evidence: [Rung 2](../../portfolio/projects/rung-2-grokking/index.md)
- [x] **Teachable artifact** — `notebooks/capstone_teaching_artifact_v23.ipynb` trains its own tiny joint model and runs the full loop **in CI** (`make reproduce-notebook`), so a notebook that CI never executes can never rot again
  - Evidence: `tests/test_teaching_artifact.py`
- [x] **Honesty ledger maintained** — all entries kept visible: [[portfolio/LEDGER|Honesty Ledger]]

## Still open (tracked in GitHub Issues, not checklist items)
- [x] **3 seeds × 20k steps, capstone** — issue #170 (GPU: `make remote-run-capstone`); run executed 2026-10-14, dissociation persists at full budget (`results/capstone_20k.json`). W&B never connected (no credentials) — closed-with-reason.
- [x] **Rung 1 standard-scale run + head validation, then the exp4/exp5 cascade** — issue #169 (GPU: `make remote-run-induction`); the detector behind every previous head count was fixed on 2026-10-19 (it measured the previous-token offset; the counts are retracted), the run now uses the corrected detector with early stop, and the cascade analyses **the same checkpoint** at Rungs 4 and 5. Run executed 2026-10-20: a head forms (3 per seed, copy-offset mass 0.81, re-measured 2026-11-17) but the probe puts the copy on a **fixed offset**, so it is a *prefix-copying* head. The content-based task that removes the shortcut is pre-registered (ADR-0033) and ran on 2026-11-09 (issue #200, below). (`results/induction_standard.json`)
- [x] **Rung 2 P=113 positive control and NO-GROK re-verdict** — issue #167 (GPU: `make remote-run-grokking`); reversed 2026-10-14, sparse circuit reproduced on both protocols. Follow-up closed: the `exp2_*` figures were regenerated from the GPU re-run (2026-10-17) and the P=59 positive control was re-measured with the energy metric (issue #196, 2026-10-19): **2 of 3 seeds sparse — MIXED**, not the SPARSE label a majority rule produces. (`results/grokking_nanda_p113.json`)
- [-] **Protocol-ablation phase diagram** — issue #168, descoped on 2026-11-20 (see the descope register). Ten pre-registered cells (the config at tag v3.5.0: the Nanda-faithful baseline plus exactly one deviation per cell, 3 seeds × 20k steps each), whose taxonomy was clarified before the first cell runs: SPARSE = 3/3, MIXED = 1–2/3, DENSE = 0/3, per-seed counts always reported. The sweep code and configs were removed after v3.5.0 and remain at that tag. **The sweep has not run yet**: no `results/phase_diagram_*.json` manifest exists, and the 2026-11-11 audit deleted a paper paragraph that described its cells as if they had.
- [x] **Content-based induction task** — issue #200: run executed 2026-11-09 and **executed again 2026-11-17 after the seeding fix** (GPU, 3 seeds × 3000 epochs, `results/induction_content.json`; the causal cascade re-run on CPU, `results/exp4_content.json`; the 2026-11-09 manifests are kept as `*_pre_seedfix.json`). **Both verdicts are now NEGATIVE on all three seeds**: the pre-registered one (the training run alone) and the causal addendum (the same run plus the cascade). Before the fix the pre-registered verdict was PARTIAL (seed 0 PARTIAL, seeds 1–2 NEGATIVE). The mechanism report (secondary by construction): the copy is content-based on 3/3 seeds and the circuit differs between seeds. What those groups compute is described on the [Rung 1 page](../../portfolio/projects/rung-1-induction-heads/index.md) (ADR-0051).
  <!-- manifest: results/induction_content.json -->
  <!-- manifest: results/exp4_content.json -->

## Links
- [[vault/07_capstone/_MOC|Capstone index and plan]]
- [[portfolio/projects/capstone/index|Capstone result]]
- [[portfolio/LEDGER|Honesty Ledger]]

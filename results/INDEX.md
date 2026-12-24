# results/INDEX — the orphan-manifest ratchet

This file is the traceability contract for `results/`. Every tracked manifest
listed here is a piece of public evidence: a reader who clones the repository
must be able to find it, verify it (`make verify-claims`) and connect it to the
document that cites it.

## Convention

- A manifest is **cited** if it appears as `<!-- manifest: results/<file>.json -->`
  in `portfolio/RESULTS.md`, `portfolio/paper/main.tex` or `vault/07_capstone/writeup.md`.
- An **orphan** manifest is tracked but cited by no current-facing document.
  Orphans are not errors by definition, but each must be listed here with a
  reason, so that `docs_audit.py` sees them and no orphan hides by silence.

## Tracked manifests

| Manifest | Cited by | Status | Notes |
|---|---|---|---|
| `results/copy_channels.json` | Rung 1 page, paper, LEDGER.md | active | Rung 1b, ADR-0051: which input of layer 2 carries the copy, 3 published models |
| `results/grokking_key_frequencies.json` | Rung 2 page, paper, LEDGER.md | active | Rung 2: accuracy with and without the key frequencies, 6 models; descriptive |
| `results/capstone_wd10_joint.json` | execution log, paper, LEDGER.md | active | Capstone, ADR-0050: both tasks, weight decay 1.0 |
| `results/capstone_wd01_solo.json` | execution log, paper, LEDGER.md | active | Capstone, ADR-0050: addition only, weight decay 0.1 |
| `results/capstone_wd10_solo.json` | execution log, paper, LEDGER.md | active | Capstone, ADR-0050: addition only, weight decay 1.0 (control) |
| `results/capstone_20k.json` | RESULTS.md, writeup.md | active | Capstone, 3 seeds x 20k steps |
| `results/capstone_20k_energy.json` | RESULTS.md | active | Capstone energy re-analysis |
| `results/exp1_induction_fixed_batches.json` | RESULTS.md | active | Rung 1 arm A |
| `results/exp1_induction_fresh_batches.json` | RESULTS.md | active | Rung 1 arm B |
| `results/exp1_induction_heads.json` | RESULTS.md | active | Rung 1 standard |
| `results/exp2_grokking.json` | RESULTS.md | active | Rung 2 grokking |
| `results/exp3_superposition.json` | paper, RESULTS.md | active | Rung 3 |
| `results/exp3_superposition_sweep.json` | paper, RESULTS.md, writeup.md | active | Rung 3 sparsity sweep |
| `results/exp4_circuit_patching.json` | paper, RESULTS.md | active | Rung 4 |
| `results/exp4_content.json` | RESULTS.md, writeup.md, checklist.md, paper | active | Causal addendum of the content task (criterion 7), executed after the run (`88147ee`), at commit `891ef46`; the two verdicts are published separately |
| `results/exp4_standard.json` | paper, RESULTS.md | active | Rung 4 standard |
| `results/exp5_real_activations.json` | paper, RESULTS.md | active | Rung 5 |
| `results/exp5_sae_n64.json` | paper, RESULTS.md, LEDGER.md | active | Rung 5, ADR-0036 sweep: 64-feature dictionary |
| `results/exp5_sae_n128.json` | paper, RESULTS.md, LEDGER.md | active | Rung 5, ADR-0036 sweep: 128-feature dictionary |
| `results/exp5_sae_n256.json` | paper, RESULTS.md, LEDGER.md | active | Rung 5, ADR-0036 sweep: 256-feature dictionary |
| `results/exp5_sae_n64_s43.json` | paper, RESULTS.md, LEDGER.md | active | Rung 5, ADR-0038: 64-feature dictionary, SAE seed 43 |
| `results/exp5_sae_n64_s44.json` | paper, RESULTS.md, LEDGER.md | active | Rung 5, ADR-0038: 64-feature dictionary, SAE seed 44 |
| `results/exp5_sae_n128_s43.json` | paper, RESULTS.md, LEDGER.md | active | Rung 5, ADR-0038: 128-feature dictionary, SAE seed 43 |
| `results/exp5_sae_n128_s44.json` | paper, RESULTS.md, LEDGER.md | active | Rung 5, ADR-0038: 128-feature dictionary, SAE seed 44 |
| `results/exp5_sae_n256_s43.json` | paper, RESULTS.md, LEDGER.md | active | Rung 5, ADR-0038: 256-feature dictionary, SAE seed 43 |
| `results/exp5_sae_n256_s44.json` | paper, RESULTS.md, LEDGER.md | active | Rung 5, ADR-0038: 256-feature dictionary, SAE seed 44 |
| `results/exp5_sae_dashboard.json` | RESULTS.md | active | Rung 5 SAE |
| `results/exp6_capstone.json` | — | **ORPHAN** | Old run of 2026-09-04, git_sha=c9f9df1, P=17, 100 steps; probably superseded by capstone_20k. Do not delete: it is historical evidence. |
| `results/gpt2_small_stage1.json` | RESULTS.md | active | Rung 7 stage 1: parity with the Hugging Face GPT-2 (gate). ADR-0034 |
| `results/gpt2_small_stage2.json` | RESULTS.md | active | Rung 7 stage 2: induction heads by attention mass. ADR-0034 |
| `results/gpt2_small_stage3.json` | RESULTS.md | active | Rung 7 stage 3: causal use of the induction heads (FAIL, reported). ADR-0034 |
| `results/gpt2_small_stage4.json` | RESULTS.md | active | Rung 7 stage 4: the indirect-object task. ADR-0034 |
| `results/gpt2_small_stage5.json` | RESULTS.md | active | Rung 7 stage 5: name movers against a random-triple control (FAIL, reported). ADR-0034 |
| `results/gpt2_small_stage6.json` | RESULTS.md | active | Rung 7 stage 6: induction heads, mean ablation (FAIL, reported). ADR-0035 |
| `results/gpt2_small_stage7.json` | RESULTS.md | active | Rung 7 stage 7: name movers, mean ablation (FAIL, reported). ADR-0035 |
| `results/gpt2_small_stage8.json` | RESULTS.md | active | Rung 7 stage 8: direct effect of each head by one-hop path patching (PASS). ADR-0035 |
| `results/exp5_sae_n64_m1.json` | RESULTS.md, LEDGER.md | active | Rung 5 sweep, 64 features, source model seed 1. ADR-0041 |
| `results/exp5_sae_n128_m1.json` | RESULTS.md, LEDGER.md | active | Rung 5 sweep, 128 features, source model seed 1. ADR-0041 |
| `results/exp5_sae_n256_m1.json` | RESULTS.md, LEDGER.md | active | Rung 5 sweep, 256 features, source model seed 1. ADR-0041 |
| `results/exp5_sae_n64_m2.json` | RESULTS.md, LEDGER.md | active | Rung 5 sweep, 64 features, source model seed 2. ADR-0041 |
| `results/exp5_sae_n128_m2.json` | RESULTS.md, LEDGER.md | active | Rung 5 sweep, 128 features, source model seed 2. ADR-0041 |
| `results/exp5_sae_n256_m2.json` | RESULTS.md, LEDGER.md | active | Rung 5 sweep, 256 features, source model seed 2. ADR-0041 |
| `results/gpt2_atp_heads.json` | RESULTS.md, LEDGER.md | active | The ADR-0040 run repeated with both values of every head, for the Rung 6 figure |
| `results/exp3_pentagon.json` | paper, RESULTS.md, LEDGER.md, writeup.md | active | Rung 3 pentagon check, 3 seeds |
| `results/exp5_sae_n64_s43_m1.json` | RESULTS.md, LEDGER.md | active | Rung 5, ADR-0043: 64 features, model 1, SAE seed 43, no resampling (ADR-0043 baseline) |
| `results/exp5_sae_n64_s44_m1.json` | RESULTS.md, LEDGER.md | active | Rung 5, ADR-0043: 64 features, model 1, SAE seed 44, no resampling (ADR-0043 baseline) |
| `results/exp5_sae_n64_m1_r200.json` | RESULTS.md, LEDGER.md | active | Rung 5, ADR-0043: 64 features, model 1, SAE seed 42, resampling |
| `results/exp5_sae_n64_s43_m1_r200.json` | RESULTS.md, LEDGER.md | active | Rung 5, ADR-0043: 64 features, model 1, SAE seed 43, resampling |
| `results/exp5_sae_n64_s44_m1_r200.json` | RESULTS.md, LEDGER.md | active | Rung 5, ADR-0043: 64 features, model 1, SAE seed 44, resampling |
| `results/exp5_sae_n64_r200.json` | RESULTS.md, LEDGER.md | active | Rung 5, ADR-0043: 64 features, model 0, resampling |
| `results/exp5_sae_n64_m2_r200.json` | RESULTS.md, LEDGER.md | active | Rung 5, ADR-0043: 64 features, model 2, resampling |
| `results/gpt2_l9h6_paths.json` | RESULTS.md, LEDGER.md | active | Rung 6: direct, total and per-receiver effects of L9H6, L9H9 and L10H0. ADR-0042 |
| `results/gpt2_atp.json` | RESULTS.md, LEDGER.md | active | Rung 6: attribution patching against exact activation patching on GPT-2 small, indirect-object task. ADR-0040 |
| `results/pythia_ablation.json` | RESULTS.md, LEDGER.md | active | Rung 1c causal test: mean ablation of the Pythia-70m induction head at steps 1000 and 143000. ADR-0039 |
| `results/pythia_formation.json` | RESULTS.md, LEDGER.md | active | Rung 1c: induction-head formation across Pythia-70m checkpoints. ADR-0037 |
| `results/grokking_nanda_p113.json` | paper, RESULTS.md | active | Rung 2 flagship |
| `results/grokking_progress_p113.json` | LEDGER.md, Rung 2 page | active | Rung 2, ADR-0044: restricted and excluded loss, 3 seeds, CPU |
| `results/sae_features.json` | Rung 5 page, paper, LEDGER.md | active | Rung 5, ADR-0049: share of features explained by token or position, against PCA |
| `results/sae_fidelity_pre_seedfix.json` | LEDGER.md (as history) | history | Rung 5, ADR-0045, as measured with unseeded dictionary weights (before 2026-12-23) |
| `results/sae_fidelity.json` | LEDGER.md, Rung 5 page | active | Rung 5, ADR-0045: loss recovered of the 64-feature SAE and a PCA baseline, 3 source models |
| `results/capstone_memorization.json` | LEDGER.md, README.md | active | Capstone, ADR-0047: modular train and held-out accuracy at 20 checkpoints per seed |
| `results/gpt2_selfrepair.json` | LEDGER.md, Rung 7 page | active | Rung 7, ADR-0046: total against direct effect of the name movers and 12 controls |
| `results/gpt2_selfrepair_adr0048.json` | LEDGER.md, Rung 7 page | active | Rung 7, ADR-0048: the self-repair test with the sign fixed, seeds 3 to 5 |
| `results/grokking_p113_gpu_reanalysis.json` | RESULTS.md | active | GPU re-analysis |
| `results/grokking_p59_repo_energy.json` | paper | active | Positive control P=59, 2/3 seeds sparse (MIXED) |
| `results/grokking_repo_p113_energy.json` | paper | active | Repo protocol P=113 |
| `results/induction_content.json` | RESULTS.md, writeup.md, checklist.md, paper (§content-task) | active | Content task run, 3 seeds x 3000 epochs — pre-registered verdict |
| `results/induction_content_derisk.json` | — | orphan (scratch) | CPU smoke run, not a record |
| `results/induction_content_derisk_fixed.json` | — | orphan (scratch) | CPU de-risk, fixed batches |
| `results/induction_content_derisk_standard.json` | paper (§content-task) | active | CPU de-risk, standard |
| `results/induction_standard.json` | paper, RESULTS.md | active | Rung 1 standard scale |
| `results/induction_standard_emergence.json` | paper | active | Emergence probe |
| `results/phase_diagram_positive_control.json` | writeup.md | active | Positive control P=59 (cited only in the writeup; if a check ignores the writeup it is an orphan too) |
| `results/probe_capstone_ab_control.json` | — | orphan (scratch) | Retune A/B, control arm |
| `results/probe_capstone_ab_offset.json` | — | orphan (scratch) | Retune A/B, offset arm |
| `results/probe_capstone_ab_reweight.json` | — | orphan (scratch) | Retune A/B, reweight arm |
| `results/probe_capstone_fixcheck.json` | 03_progress-log.md:333 | **ORPHAN (allowlist)** | Kill-drill fixcheck, cited in 03_progress-log.md:333. Not in RESULTS.md, the paper or the writeup. |
| `results/probe_capstone_resume.json` | 03_progress-log.md:335 | **ORPHAN (allowlist)** | Kill-drill resume, cited in 03_progress-log.md:335. Not in RESULTS.md, the paper or the writeup. |
| `results/probe_capstone_shakedown.json` | — | orphan (scratch) | Capstone shakedown |
| `results/exp1_induction_fixed_batches_pre_seedfix.json` | RESULTS.md (as history) | history | Rung 1 arm A, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/exp1_induction_fixed_batches.json` |
| `results/exp1_induction_fresh_batches_pre_seedfix.json` | RESULTS.md (as history) | history | Rung 1 arm B, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/exp1_induction_fresh_batches.json` |
| `results/exp1_induction_heads_pre_seedfix.json` | RESULTS.md (as history) | history | Rung 1 quick multi-seed, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/exp1_induction_heads.json` |
| `results/exp3_superposition_pre_seedfix.json` | RESULTS.md (as history) | history | Rung 3 single sparsity, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/exp3_superposition.json` |
| `results/exp3_superposition_sweep_pre_seedfix.json` | RESULTS.md (as history) | history | Rung 3 sparsity sweep, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/exp3_superposition_sweep.json` |
| `results/exp4_circuit_patching_pre_seedfix.json` | RESULTS.md (as history) | history | Rung 4 quick multi-seed, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/exp4_circuit_patching.json` |
| `results/exp4_content_pre_seedfix.json` | RESULTS.md (as history) | history | Rung 1b causal addendum, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/exp4_content.json` |
| `results/exp4_standard_pre_seedfix.json` | RESULTS.md (as history) | history | Rung 4 cascade on the standard-scale checkpoint, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/exp4_standard.json` |
| `results/exp5_real_activations_pre_seedfix.json` | RESULTS.md (as history) | history | Rung 5 real activations, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/exp5_real_activations.json` |
| `results/induction_content_pre_seedfix.json` | RESULTS.md (as history) | history | Rung 1b content task, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/induction_content.json` |
| `results/induction_standard_pre_seedfix.json` | RESULTS.md (as history) | history | Rung 1 standard scale, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/induction_standard.json` |
| `results/induction_standard_emergence_pre_seedfix.json` | RESULTS.md (as history) | history | Rung 1 emergence run, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/induction_standard_emergence.json` |

## Explicit allowlist (capstone / probe)

The following manifests are orphans with respect to `RESULTS.md`,
`paper/main.tex` and `writeup.md`, but are kept on purpose as evidence of the
kill drill and the resume, listed in the process archive at tag `v3.5.0`:

- `results/probe_capstone_fixcheck.json`
- `results/probe_capstone_resume.json`

## content_verdict.json

`results/content_verdict.json` is **gitignored** (`.gitignore`): it is a
derived artifact, regenerated with `make content-verdict` from its input
manifests (`induction_content.json`, and `exp4_content.json` when it exists).
It is not a `ResultsManifest`, it is not pinned, and it has no row in this
index.

## How to use this file

`make docs-audit` checks that every current-facing document declaring a status
carries the tag of the manifest behind it. This index is the reverse register:
it lists the tracked manifests and states which ones are orphans and why. If a
new manifest appears in `results/` without a row here, the ratchet fails.

# Index of the run records

Every number published here comes from one of these files. `make verify-claims` checks that each is tracked, was recorded
from a clean tree and is well formed; `make docs-audit` checks that each has a row below, that every row has a file, and
that "Used by" names exactly the documents that carry the tag (`python scripts/docs_audit.py --write-index` rewrites it).
Two records are used by nothing today and are kept because older documents refer to them.

## Records behind the published numbers

| Record | Used by | What it is |
|---|---|---|
| `results/circuit_census.json` | README.md, Ledger, RESULTS.md, essay, paper, workshop paper, Rung 1 page | Rung 1b, ADR-0052: which inputs of layer 2 are enough to copy, 30 models, with their labels while training |
| `results/circuit_origin.json` | README.md, Ledger, RESULTS.md, workshop paper, Rung 1 page | Rung 1b, ADR-0056: which family copies at epoch 250, for 12 initial weights crossed with 10 data streams, 120 models |
| `results/circuit_drift.json` | README.md, Ledger, RESULTS.md, workshop paper, Rung 1 page | Rung 1b, ADR-0057: how far the circuit moves from epoch 250 to 3000, the 30 census models and their twins without weight decay |
| `results/circuit_settled.json` | README.md, Ledger, RESULTS.md, workshop paper, Rung 1 page | Rung 1b, ADR-0058: 28 trained models continued from epoch 250 with and without weight decay |
| `results/copy_channels.json` | Ledger, paper, Rung 1 page | Rung 1b, ADR-0051: which input of layer 2 carries the copy, 3 published models |
| `results/grokking_key_frequencies.json` | README.md, Ledger, RESULTS.md, essay, paper, Rung 2 page | Rung 2: accuracy with and without the key frequencies, 6 models; descriptive |
| `results/capstone_causal_frequencies.json` | Ledger, paper, capstone page | Capstone, ADR-0053: accuracy with and without the frequencies that matter, 3 seeds |
| `results/capstone_wd10_joint_rerun.json` | Ledger | Capstone: the joint arm at weight decay 1.0 trained again, to keep its weights for ADR-0053 |
| `results/capstone_wd10_joint.json` | README.md, Ledger, RESULTS.md, paper, capstone page | Capstone, ADR-0050: both tasks, weight decay 1.0 |
| `results/capstone_wd01_solo.json` | README.md, Ledger, RESULTS.md, paper, capstone page | Capstone, ADR-0050: addition only, weight decay 0.1 |
| `results/capstone_wd10_solo.json` | Ledger, paper, capstone page | Capstone, ADR-0050: addition only, weight decay 1.0 (control) |
| `results/capstone_20k.json` | README.md, Ledger, RESULTS.md, paper, rung index, capstone page | Capstone, 3 seeds x 20k steps |
| `results/capstone_20k_energy.json` | nothing | Capstone energy re-analysis. Script `capstone_energy_from_checkpoints.py` at tag `v3.8.0` |
| `results/exp1_induction_fixed_batches.json` | Ledger, Rung 1 page | Rung 1 arm A |
| `results/exp1_induction_fresh_batches.json` | Ledger, Rung 1 page | Rung 1 arm B |
| `results/exp1_induction_heads.json` | Rung 1 page | Rung 1 standard |
| `results/exp2_grokking.json` | nothing | Rung 2 grokking. Written by `manifest_from_checkpoints.py`, at tag `v3.8.0` |
| `results/exp3_superposition.json` | README.md, RESULTS.md, paper, rung index, Rung 3 page, 02_skill-tree.md, results-manifests-and-provenance.md | Rung 3 |
| `results/exp3_superposition_sweep.json` | README.md, RESULTS.md, paper, Rung 3 page, 02_skill-tree.md | Rung 3 sparsity sweep |
| `results/exp4_circuit_patching.json` | Rung 4 page | Rung 4 |
| `results/exp4_content.json` | Ledger, Rung 1 page, checklist.md | Causal addendum of the content task (criterion 7), executed after the run (`88147ee`), at commit `891ef46`; the two verdicts are published separately |
| `results/exp4_standard.json` | README.md, RESULTS.md, paper, Rung 1 page, Rung 4 page, 02_skill-tree.md | Rung 4 standard |
| `results/exp5_real_activations.json` | README.md, RESULTS.md, paper, rung index, Rung 5 page, 02_skill-tree.md | Rung 5 |
| `results/exp5_sae_n64.json` | Ledger, Rung 5 page, 02_skill-tree.md | Rung 5, ADR-0036 sweep: 64-feature dictionary |
| `results/exp5_sae_n128.json` | Ledger, Rung 5 page | Rung 5, ADR-0036 sweep: 128-feature dictionary |
| `results/exp5_sae_n256.json` | Ledger, Rung 5 page | Rung 5, ADR-0036 sweep: 256-feature dictionary |
| `results/exp5_sae_n64_s43.json` | Ledger, Rung 5 page | Rung 5, ADR-0038: 64-feature dictionary, SAE seed 43 |
| `results/exp5_sae_n64_s44.json` | Ledger, Rung 5 page | Rung 5, ADR-0038: 64-feature dictionary, SAE seed 44 |
| `results/exp5_sae_n128_s43.json` | Ledger, Rung 5 page | Rung 5, ADR-0038: 128-feature dictionary, SAE seed 43 |
| `results/exp5_sae_n128_s44.json` | Ledger, Rung 5 page | Rung 5, ADR-0038: 128-feature dictionary, SAE seed 44 |
| `results/exp5_sae_n256_s43.json` | Ledger, Rung 5 page | Rung 5, ADR-0038: 256-feature dictionary, SAE seed 43 |
| `results/exp5_sae_n256_s44.json` | Ledger, Rung 5 page | Rung 5, ADR-0038: 256-feature dictionary, SAE seed 44 |
| `results/exp5_sae_dashboard.json` | Rung 5 page | Rung 5 SAE |
| `results/gpt2_small_stage1.json` | Rung 7 page | Rung 7 stage 1: parity with the Hugging Face GPT-2 (gate). ADR-0034 |
| `results/gpt2_small_stage2.json` | paper, rung index, Rung 7 page | Rung 7 stage 2: induction heads by attention mass. ADR-0034 |
| `results/gpt2_small_stage3.json` | Rung 7 page | Rung 7 stage 3: causal use of the induction heads (FAIL, reported). ADR-0034 |
| `results/gpt2_small_stage4.json` | Rung 7 page | Rung 7 stage 4: the indirect-object task. ADR-0034 |
| `results/gpt2_small_stage5.json` | paper, Rung 7 page | Rung 7 stage 5: name movers against a random-triple control (FAIL, reported). ADR-0034 |
| `results/gpt2_small_stage6.json` | Ledger, Rung 7 page | Rung 7 stage 6: induction heads, mean ablation (FAIL, reported). ADR-0035 |
| `results/gpt2_small_stage7.json` | Ledger, paper, Rung 7 page | Rung 7 stage 7: name movers, mean ablation (FAIL, reported). ADR-0035 |
| `results/gpt2_small_stage8.json` | Ledger, paper, Rung 7 page | Rung 7 stage 8: direct effect of each head by one-hop path patching (PASS). ADR-0035 |
| `results/exp5_sae_n64_m1.json` | Ledger, paper, Rung 5 page | Rung 5 sweep, 64 features, source model seed 1. ADR-0041 |
| `results/exp5_sae_n128_m1.json` | Ledger, Rung 5 page | Rung 5 sweep, 128 features, source model seed 1. ADR-0041 |
| `results/exp5_sae_n256_m1.json` | Ledger, Rung 5 page | Rung 5 sweep, 256 features, source model seed 1. ADR-0041 |
| `results/exp5_sae_n64_m2.json` | Ledger, Rung 5 page | Rung 5 sweep, 64 features, source model seed 2. ADR-0041 |
| `results/exp5_sae_n128_m2.json` | Ledger, Rung 5 page | Rung 5 sweep, 128 features, source model seed 2. ADR-0041 |
| `results/exp5_sae_n256_m2.json` | Ledger, Rung 5 page | Rung 5 sweep, 256 features, source model seed 2. ADR-0041 |
| `results/gpt2_atp_heads.json` | Ledger, Rung 6 page | The ADR-0040 run repeated with both values of every head, for the Rung 6 figure |
| `results/exp3_pentagon.json` | Ledger, Rung 3 page | Rung 3 pentagon check, 3 seeds |
| `results/exp5_sae_n64_s43_m1.json` | Ledger, Rung 5 page | Rung 5, ADR-0043: 64 features, model 1, SAE seed 43, no resampling (ADR-0043 baseline) |
| `results/exp5_sae_n64_s44_m1.json` | Ledger, Rung 5 page | Rung 5, ADR-0043: 64 features, model 1, SAE seed 44, no resampling (ADR-0043 baseline) |
| `results/exp5_sae_n64_m1_r200.json` | Ledger, Rung 5 page | Rung 5, ADR-0043: 64 features, model 1, SAE seed 42, resampling |
| `results/exp5_sae_n64_s43_m1_r200.json` | Ledger, Rung 5 page | Rung 5, ADR-0043: 64 features, model 1, SAE seed 43, resampling |
| `results/exp5_sae_n64_s44_m1_r200.json` | Ledger, Rung 5 page | Rung 5, ADR-0043: 64 features, model 1, SAE seed 44, resampling |
| `results/exp5_sae_n64_r200.json` | Ledger, Rung 5 page | Rung 5, ADR-0043: 64 features, model 0, resampling |
| `results/exp5_sae_n64_m2_r200.json` | Ledger, Rung 5 page | Rung 5, ADR-0043: 64 features, model 2, resampling |
| `results/gpt2_l9h6_paths.json` | Ledger, paper, Rung 6 page | Rung 6: direct, total and per-receiver effects of L9H6, L9H9 and L10H0. ADR-0042 |
| `results/gpt2_atp.json` | README.md, Ledger, RESULTS.md, paper, Rung 6 page, attribution-patching.md | Rung 6: attribution patching against exact activation patching on GPT-2 small, indirect-object task. ADR-0040 |
| `results/pythia_ablation.json` | README.md, Ledger, RESULTS.md, paper, Rung 1 page | Rung 1c causal test: mean ablation of the Pythia-70m induction head at steps 1000 and 143000. ADR-0039 |
| `results/pythia_formation.json` | Ledger, paper, Rung 1 page | Rung 1c: induction-head formation across Pythia-70m checkpoints. ADR-0037 |
| `results/grokking_nanda_p113.json` | CONTEXT.md, README.md, Ledger, RESULTS.md, essay, paper, rung index, Rung 2 page, 02_skill-tree.md | Rung 2 flagship |
| `results/grokking_progress_p113.json` | README.md, Ledger, RESULTS.md, paper, Rung 2 page | Rung 2, ADR-0044: restricted and excluded loss, 3 seeds, CPU |
| `results/sae_copied_token.json` | README.md, Ledger, RESULTS.md, paper, Rung 5 page | Rung 5, ADR-0055: share of features that follow the token about to be copied, against PCA |
| `results/sae_features.json` | Ledger, paper, Rung 5 page | Rung 5, ADR-0049: share of features explained by token or position, against PCA |
| `results/sae_fidelity.json` | README.md, Ledger, RESULTS.md, paper, Rung 5 page | Rung 5, ADR-0045: loss recovered of the 64-feature SAE and a PCA baseline, 3 source models |
| `results/capstone_memorization.json` | README.md, Ledger, RESULTS.md, paper, capstone page | Capstone, ADR-0047: modular train and held-out accuracy at 20 checkpoints per seed |
| `results/gpt2_selfrepair.json` | README.md, Ledger, RESULTS.md, Rung 7 page | Rung 7, ADR-0046: total against direct effect of the name movers and 12 controls |
| `results/gpt2_repair_sources.json` | Ledger, paper, Rung 7 page | Rung 7, ADR-0054: the hidden effect split into later heads, MLPs and LayerNorm, seeds 6 to 8 |
| `results/gpt2_selfrepair_adr0048.json` | README.md, Ledger, RESULTS.md, paper, Rung 7 page | Rung 7, ADR-0048: the self-repair test with the sign fixed, seeds 3 to 5 |
| `results/grokking_p59_repo_energy.json` | Ledger, Rung 2 page | Positive control P=59, 2/3 seeds sparse (MIXED) |
| `results/grokking_repo_p113_energy.json` | Ledger, essay, paper, Rung 2 page | Repo protocol P=113 |
| `results/induction_content.json` | CONTEXT.md, Ledger, paper, workshop paper, rung index, Rung 1 page, checklist.md | Content task run, 3 seeds x 3000 epochs — pre-registered verdict |
| `results/induction_content_derisk_standard.json` | Ledger | CPU de-risk, standard |
| `results/induction_standard.json` | CONTEXT.md, README.md, RESULTS.md, essay, paper, rung index, Rung 1 page, 02_skill-tree.md | Rung 1 standard scale |
| `results/induction_standard_emergence.json` | Rung 1 page | Emergence probe |
| `results/induction_content_pre_seedfix.json` | paper, Rung 1 page | Rung 1b content task, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/induction_content.json` |

## History

Records that no current page rests on. They are kept, unedited, because the [Honesty Ledger](../portfolio/LEDGER.md) and the
decision records refer to them. They moved from `results/` to `results/history/` on 2026-12-24; older documents and tags name
the old place.

| Record | What it is |
|---|---|
| `results/history/exp6_capstone.json` | Old run of 2026-09-04, git_sha=c9f9df1, P=17, 100 steps; probably superseded by capstone_20k. Do not delete: it is historical evidence. |
| `results/history/sae_fidelity_pre_seedfix.json` | Rung 5, ADR-0045, as measured with unseeded dictionary weights (before 2026-12-23) |
| `results/history/grokking_p113_gpu_reanalysis.json` | GPU re-analysis |
| `results/history/induction_content_derisk.json` | CPU smoke run, not a record |
| `results/history/induction_content_derisk_fixed.json` | CPU de-risk, fixed batches |
| `results/history/phase_diagram_positive_control.json` | Positive control P=59 (cited only in the writeup; if a check ignores the writeup it is an orphan too) |
| `results/history/probe_capstone_ab_control.json` | Retune A/B, control arm |
| `results/history/probe_capstone_ab_offset.json` | Retune A/B, offset arm |
| `results/history/probe_capstone_ab_reweight.json` | Retune A/B, reweight arm |
| `results/history/probe_capstone_fixcheck.json` | Kill-drill fixcheck, cited in 03_progress-log.md:333. Not in RESULTS.md, the paper or the writeup. |
| `results/history/probe_capstone_resume.json` | Kill-drill resume, cited in 03_progress-log.md:335. Not in RESULTS.md, the paper or the writeup. |
| `results/history/probe_capstone_shakedown.json` | Capstone shakedown |
| `results/history/exp1_induction_fixed_batches_pre_seedfix.json` | Rung 1 arm A, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/exp1_induction_fixed_batches.json` |
| `results/history/exp1_induction_fresh_batches_pre_seedfix.json` | Rung 1 arm B, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/exp1_induction_fresh_batches.json` |
| `results/history/exp1_induction_heads_pre_seedfix.json` | Rung 1 quick multi-seed, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/exp1_induction_heads.json` |
| `results/history/exp3_superposition_pre_seedfix.json` | Rung 3 single sparsity, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/exp3_superposition.json` |
| `results/history/exp3_superposition_sweep_pre_seedfix.json` | Rung 3 sparsity sweep, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/exp3_superposition_sweep.json` |
| `results/history/exp4_circuit_patching_pre_seedfix.json` | Rung 4 quick multi-seed, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/exp4_circuit_patching.json` |
| `results/history/exp4_content_pre_seedfix.json` | Rung 1b causal addendum, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/exp4_content.json` |
| `results/history/exp4_standard_pre_seedfix.json` | Rung 4 cascade on the standard-scale checkpoint, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/exp4_standard.json` |
| `results/history/exp5_real_activations_pre_seedfix.json` | Rung 5 real activations, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/exp5_real_activations.json` |
| `results/history/induction_standard_pre_seedfix.json` | Rung 1 standard scale, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/induction_standard.json` |
| `results/history/induction_standard_emergence_pre_seedfix.json` | Rung 1 emergence run, as measured before the seeding fix (2026-11-16). Kept unedited; the live manifest is `results/induction_standard_emergence.json` |

`grokking_p113_gpu_reanalysis.json` was written by `manifest_from_checkpoints.py`, at tag `v3.8.0`.

`results/content_verdict.json` is derived, not a record, and is not tracked. Its script, [`content_verdict.py`](https://github.com/AlessioBrillo/from-gradient-to-transformer/blob/v4.0.0/src/experiments/content_verdict.py), is at tag `v4.0.0`.

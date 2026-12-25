---
tags: [portfolio, results]
---

# Honesty Ledger

Every audit that caught a real problem in this repository, newest first. The results themselves are in [RESULTS](RESULTS.md); this file is the record of how that record was corrected.

<!-- manifest: results/grokking_nanda_p113.json -->
<!-- manifest: results/grokking_repo_p113_energy.json -->
<!-- manifest: results/grokking_p59_repo_energy.json -->
<!-- manifest: results/induction_content.json -->
<!-- manifest: results/exp4_content.json -->
<!-- manifest: results/exp1_induction_fixed_batches.json -->
<!-- manifest: results/exp1_induction_fresh_batches.json -->

## The mistakes, by kind

Almost every entry below is one of six mistakes. The date is the entry where it was found.

| Kind | Example here | The habit that catches it |
|---|---|---|
| The metric measures something else | L1 mass read a sparse circuit as dense (2026-10-14); `top1 − top2` measured confidence (2026-08-01) | Run the metric on an input whose answer you know |
| The test shares the bug | A planted head with the detector's own wrong offset (2026-10-19) | Write the test from the definition |
| The rule allows only one mechanism | A "K-composition" score that detects composition through the query (2026-12-23) | Cut each channel, not only the expected one |
| The rule itself is miscalibrated | A sign error (2026-12-21); a fall of 30% asked where the source reports 5% (2026-12-23) | Work the rule on published numbers before the run |
| The run is not the run you think | A seed that did not pin the weights (2026-11-12); a lock file that dirtied clones (2026-12-12) | Run one command twice, from a clean clone |
| The words outlive the evidence | A retracted reading kept in the paper beside its own figure (2026-12-23); numbers with no record (2026-10-11) | Say each number once and link to it |

## The turns that changed the claims

| When | Believed | Found |
|---|---|---|
| 2026-08-01 | Head ablation and patching backed the causal claims | They never intervened on what they named |
| 2026-10-11 | A passing check meant every number was backed | The best finding had no run record |
| 2026-10-14 | The grokking model was dense | The metric added up noise; the circuit is sparse |
| 2026-10-19 | No head copies, at any scale | The detector read another head, and its test agreed |
| 2026-10-20 | The head that then appeared was an induction head | It copies by fixed position |
| 2026-11-17 | A seed fixes the model | The weights were drawn before the seed was set |
| 2026-12-11 | The 64-feature dictionary is robust | Not on another source model, until dead features are restarted |
| 2026-12-22 | The name movers did not matter | Later components hide 86% of their direct effect |
| 2026-12-23 | Checked numbers make the text right | The paper contradicted its own figure |
| 2026-12-24 | Copying by content is one circuit, or two | Thirty models, two families, and circuits that move while the behaviour stays |

Most rows are the same event: a claim passed its checks because no check looked at the thing claimed.

## Index of audits

| Date | Audit |
|------|-------|
| 2026-12-24 | [ADR-0053 run record: a few frequencies carry most of the capstone's addition, and the rule fails by a few points](#2026-12-24--adr-0053-run-record-a-few-frequencies-carry-most-of-the-capstones-addition-and-the-rule-fails-by-a-few-points) |
| 2026-12-24 | [ADR-0052 run record: no single circuit copies, and a third of the models change circuit while they train](#2026-12-24--adr-0052-run-record-no-single-circuit-copies-and-a-third-of-the-models-change-circuit-while-they-train) |
| 2026-12-24 | [ADR-0055 run record: the dictionary features follow the token about to be copied](#2026-12-24--adr-0055-run-record-the-dictionary-features-follow-the-token-about-to-be-copied) |
| 2026-12-24 | [ADR-0054 run record: later attention heads hide the name movers' effect, not the LayerNorm or the MLPs](#2026-12-24--adr-0054-run-record-later-attention-heads-hide-the-name-movers-effect-not-the-layernorm-or-the-mlps) |
| 2026-12-23 | [ADR-0049 run record: most dictionary features track neither the token nor the position, and two runs were not seeded](#2026-12-23--adr-0049-run-record-most-dictionary-features-track-neither-the-token-nor-the-position-and-two-runs-were-not-seeded) |
| 2026-12-23 | [ADR-0050 run record: with enough weight decay the capstone learns both tasks](#2026-12-23--adr-0050-run-record-with-enough-weight-decay-the-capstone-learns-both-tasks) |
| 2026-12-23 | [ADR-0051 run record: the content copy uses a circuit the account did not contain](#2026-12-23--adr-0051-run-record-the-content-copy-uses-a-circuit-the-account-did-not-contain) |
| 2026-12-23 | [The paper contradicted its own figure, and other sentences the checks could not read](#2026-12-23--the-paper-contradicted-its-own-figure-and-other-sentences-the-checks-could-not-read) |
| 2026-12-22 | [ADR-0048 run record: with the sign fixed, the name movers' direct effect is compensated downstream, on seeds not used before](#2026-12-22--adr-0048-run-record-with-the-sign-fixed-the-name-movers-direct-effect-is-compensated-downstream-on-seeds-not-used-before) |
| 2026-12-21 | [ADR-0045 run record: the 64-feature SAE preserves the model's behaviour and beats a PCA of the same size](#2026-12-21--adr-0045-run-record-the-64-feature-sae-preserves-the-models-behaviour-and-beats-a-pca-of-the-same-size) |
| 2026-12-21 | [ADR-0047 run record: the joint capstone model memorizes modular addition](#2026-12-21--adr-0047-run-record-the-joint-capstone-model-memorizes-modular-addition) |
| 2026-12-21 | [ADR-0046 run record: the pre-registered self-repair statistic has the wrong sign for a negative direct effect](#2026-12-21--adr-0046-run-record-the-pre-registered-self-repair-statistic-has-the-wrong-sign-for-a-negative-direct-effect) |
| 2026-12-21 | [ADR-0044 run record: restricted loss does not lead validation loss on any seed](#2026-12-21--adr-0044-run-record-restricted-loss-does-not-lead-validation-loss-on-any-seed) |
| 2026-12-12 | [A clean clone could not record a clean run, and one public number had no manifest](#2026-12-12--a-clean-clone-could-not-record-a-clean-run-and-one-public-number-had-no-manifest) |
| 2026-12-12 | [ADR-0043 run record: with dead-feature resampling the 64-feature dictionary passes on all three source models](#2026-12-12--adr-0043-run-record-with-dead-feature-resampling-the-64-feature-dictionary-passes-on-all-three-source-models) |
| 2026-12-12 | [ADR-0042 run record: the negative and backup name movers account for L9H6's two verdicts](#2026-12-12--adr-0042-run-record-the-negative-and-backup-name-movers-account-for-l9h6s-two-verdicts) |
| 2026-12-11 | [ADR-0041 run record: the 64-feature dictionary passes on two source models of three, so "robust" is withdrawn](#2026-12-11--adr-0041-run-record-the-64-feature-dictionary-passes-on-two-source-models-of-three-so-robust-is-withdrawn) |
| 2026-12-11 | [The record had not followed the experiments: a contradiction, a paper without Pythia, and a ratchet that missed it](#2026-12-11--the-record-had-not-followed-the-experiments-a-contradiction-a-paper-without-pythia-and-a-ratchet-that-missed-it) |
| 2026-12-11 | [ADR-0040 run record: attribution patching ranks GPT-2's heads like exact patching; the first manifest was dirty and was thrown away](#2026-12-11--adr-0040-run-record-attribution-patching-ranks-gpt-2s-heads-like-exact-patching-the-first-manifest-was-dirty-and-was-thrown-away) |
| 2026-12-10 | [ADR-0039 run record: the Pythia-70m induction head is causally used; the first two remote runs were thrown away](#2026-12-10--adr-0039-run-record-the-pythia-70m-induction-head-is-causally-used-the-first-two-remote-runs-were-thrown-away) |
| 2026-12-08 | [ADR-0038 run record: the sweep verdicts hold on three SAE seeds](#2026-12-08--adr-0038-run-record-the-sweep-verdicts-hold-on-three-sae-seeds) |
| 2026-12-08 | [ADR-0037 run record: the induction head of Pythia-70m appears between steps 512 and 1000](#2026-12-08--adr-0037-run-record-the-induction-head-of-pythia-70m-appears-between-steps-512-and-1000) |
| 2026-12-07 | [ADR-0036 run record: a 64-feature dictionary passes, 128 and 256 fail](#2026-12-07--adr-0036-run-record-a-64-feature-dictionary-passes-128-and-256-fail) |
| 2026-12-06 | [The record contradicted itself after v3.0.0: moved links, a rule stated three ways, and checks that were not what the documents said](#2026-12-06--the-record-contradicted-itself-after-v300-moved-links-a-rule-stated-three-ways-and-checks-that-were-not-what-the-documents-said) |
| 2026-11-21 | [ADR-0035 run record: two stages FAIL, one PASSES, and two runs were thrown away](#2026-11-21--adr-0035-run-record-two-stages-fail-one-passes-and-two-runs-were-thrown-away) |
| 2026-11-17 | [The record described models it never trained, and a rule nobody enforced](#2026-11-17--the-record-described-models-it-never-trained-and-a-rule-nobody-enforced) |
| 2026-11-12 | [The run seed did not pin the model's initial weights: two commands of one configuration disagreed](#2026-11-12--the-run-seed-did-not-pin-the-models-initial-weights-two-commands-of-one-configuration-disagreed) |
| 2026-11-11 | [The published verdict was not the verdict the code computes, and the run's strongest numbers were never published](#2026-11-11--the-published-verdict-was-not-the-verdict-the-code-computes-and-the-runs-strongest-numbers-were-never-published) |
| 2026-11-04 | [Finalization of Content Task Instrumentation](#2026-11-04--finalization-of-content-task-instrumentation) |
| 2026-10-25 | [The content-task instrument cannot measure its own question: wrong chance level, invalid shares, an empty candidate group, and a missing standard-geometry de-risk](#2026-10-25--the-content-task-instrument-cannot-measure-its-own-question-wrong-chance-level-invalid-shares-an-empty-candidate-group-and-a-missing-standard-geometry-de-risk) |
| 2026-10-22 | [The content-task run could not have produced a verdict: a KeyError, a gate with no manifest, and a probe that contradicted the addendum](#2026-10-22--the-content-task-run-could-not-have-produced-a-verdict-a-keyerror-a-gate-with-no-manifest-and-a-probe-that-contradicted-the-addendum) |
| 2026-10-19 | [The induction detector measured the previous-token head: every "0 / N heads" was a statement about the detector](#2026-10-19--the-induction-detector-measured-the-previous-token-head-every-0--n-heads-was-a-statement-about-the-detector) |
| 2026-10-14 | [The NO-GROK verdict was the metric's fault: the sparse circuit was there all along](#2026-10-14--the-no-grok-verdict-was-the-metrics-fault-the-sparse-circuit-was-there-all-along) |
| 2026-10-11 | [Integrity pass: the one solid finding had no manifest behind it](#2026-10-11--integrity-pass-the-one-solid-finding-had-no-manifest-behind-it) |
| 2026-10-08 | [Integrity pass: a paper section written ahead of its data](#2026-10-08--integrity-pass-a-paper-section-written-ahead-of-its-data) |
| 2026-08-02 | [Micro-Phase 8, the Evidence Pass: correct-but-unmeasured code gets measured](#2026-08-02--micro-phase-8-the-evidence-pass-correct-but-unmeasured-code-gets-measured) |
| 2026-08-01 | [Validity Pass: three causal claims were measuring the wrong thing](#2026-08-01--validity-pass-three-causal-claims-were-measuring-the-wrong-thing) |
| 2026-07-26 | [Reproducibility Audit: Real Bug Found, Claims Reconciled to Evidence](#2026-07-26--reproducibility-audit-real-bug-found-claims-reconciled-to-evidence) |

All entries stay here: the point of this file is to make it easy to see the trend (are correctness problems getting caught faster, or accumulating?),
not to keep only the latest one.

## 2026-12-24 — ADR-0053 run record: a few frequencies carry most of the capstone's addition, and the rule fails by a few points

<!-- manifest: results/capstone_causal_frequencies.json -->
<!-- manifest: results/capstone_wd10_joint_rerun.json -->

The arm "joint, 1.0" of ADR-0050 was trained again on a Kaggle GPU at `fab5fac`, this time keeping the weights. Its accuracies
equal the published ones to four decimals. The frequencies were measured on a CPU from a clean clone of `b262dad`.

| Seed | Frequencies chosen on training equations | Accuracy with only those | Without them | Best of ten random sets | Frequencies needed for 0.9 on new equations |
|---|---|---|---|---|---|
| 0 | 5 | 0.947 | 0.291 | 0.364 | 5 |
| 1 | 4 | 0.859 | 0.198 | 0.304 | 5 |
| 2 | 4 | 0.866 | 0.200 | 0.403 | 5 |

- **FAIL: one seed of three passes, and two were needed.** All three use at most 13 frequencies and lose the answer without
  them, but on seeds 1 and 2 the chosen ones give 0.859 and 0.866 on new equations, against the 0.9 asked.
- **What the numbers say, without a verdict.** This model is not dense in the sense that matters. Four or five of 56
  frequencies do most of the addition while they hold 39% to 46% of the energy. The energy rule counts 37 to 39. Random sets of
  the same size reach at most 0.40.
- **Why the rule failed.** It took the smallest set that reaches 0.9 on *training* equations and asked for 0.9 on new ones, with
  no margin between the two. On the models of Rung 2, used to try it, that gap was not visible. With 5 frequencies every seed passes
  0.9 on new equations; this last column was added after the verdict.
- **What is left over.** Without those frequencies accuracy is still 0.20 to 0.29, far above chance (0.009) and above the Rung 2
  models. The weaker frequencies carry part of the answer here.
- **An incident.** The first GPU run died after 75 minutes: the folder for its checkpoints did not exist. The code now creates it
  before training, and the save was rehearsed in a fresh clone before the second run.

## 2026-12-24 — ADR-0052 run record: no single circuit copies, and a third of the models change circuit while they train

<!-- manifest: results/circuit_census.json -->

Thirty models trained together on a Kaggle T4 at commit `c366a4f` (8.3 hours; the speed probe projected 15.7 hours for sixty,
so the rule of the ADR chose thirty). Labels measured on a CPU from a clean clone of `a8582b3`. All thirty copy.

| Smallest set of inputs that is enough | Models | Share, 95% interval |
|---|---|---|
| Key and value (a relay) | 17 | 57% [39–73] |
| Query, key and value | 5 | 17% [7–34] |
| Query (a pointer) | 4 | 13% [5–30] |
| Key | 2 | 7% [2–21] |
| Query and value | 1 | 3% [1–17] |
| Query and key | 1 | 3% [1–17] |

- **All three verdicts PASS.** Every model gets a single label; the most common one is below 90% of the models; the rule of
  ADR-0033 confirms a head in 6 of 30, 20% [10–37].
- **The first verdict proves little, and I should have seen it.** A model that copies can always do it with all three inputs, so
  `QKV` is available to nearly every model and `none` to nearly no one: the rule could hardly fail. `QKV` says that no smaller
  set is enough, not how the model works. Labels that do say something cover 25 of 30, 83%, below the 90% asked.
- **The rule of ADR-0033 fires only where the query matters.** It confirms the four pointers and two mixed models, and none
  of the 17 relays.
- **Not looked for, so descriptive: two families.** With layer 1 kept in query and key but not in the value, accuracy is at
  most 0.02 in 22 models and at least 0.88 in 8. Nothing is in between.
- **Not looked for, so descriptive: circuits move.** Eleven models end with another label than they had at epoch 250, when all of
  them already copied. In all eleven the query enters. Both observations need a rule fixed first, on new models.
- **Robustness.** Replacing layer 1's output by that of another sequence, instead of the mean, gives the same label in 25 of 30.
  With a threshold of 0.8 or 0.95 in place of 0.9 the relay counts 18 and 17.
- **What a seed is here.** Each model has its own initial weights and its own data. The census says that circuits differ between
  seeds, not which of the two decides.

## 2026-12-24 — ADR-0055 run record: the dictionary features follow the token about to be copied

<!-- manifest: results/sae_copied_token.json -->

Run from a clean clone of `7b143f5`, CPU, 74 minutes.

- **PASS on all three source models.** Of the live features 83%, 98% and 92% follow the token the model is about to copy.
  At the same positions almost none follows the current token or the position.
- **What it says about ADR-0049.** That test asked about two labels and found at most 8%. Its verdicts stand, but "not
  nameable" was a statement about the list of labels. It is the same mistake as the rule of Rung 1b, which listed one
  mechanism.
- **What it does not say.** No feature can be read as one token. Half of a feature's activation is spread over 187 to 329
  tokens (median), as the ADR had to expect from 64 features and 2048 tokens.
- **Principal components do it too, less often:** 70%, 69% and 50%. They follow the current token in 23% to 42% of cases, so the
  dictionary separates the output from the input better than PCA does. That comparison had no rule.

## 2026-12-24 — ADR-0054 run record: later attention heads hide the name movers' effect, not the LayerNorm or the MLPs

<!-- manifest: results/gpt2_repair_sources.json -->

Run from a clean clone of `7b143f5`, CPU, seeds 6 to 8, not used before.

- **PASS on the pooled seeds and on each.** Of the name movers' direct effect 87% is hidden, and later attention
  heads account for 88% on their own. The final LayerNorm's scale adds 2% and later MLPs take back 3%. The parts are
  exact: they add up to the total with no remainder.
- **What it supports.** The pages have said "later heads compensate" since 2026-12-22. ADR-0048 had not measured the source.
  It is now measured.
- **Not the same for the three.** The hidden share is 1.45 for L9H6, 0.79 for L9H9 and 0.41 for L10H0. The group rule passes; L10H0
  alone would not reach the 0.5 it asks.
- **Against the literature.** Rushing and Nanda (2024) find that the LayerNorm can repair up to about 30% of a direct effect.
  Here it repairs about 2%. That is one task and three heads, not a contradiction of an average over many.
- **The controls stay weak.** The strongest unnamed heads of layers 9 and 10 have direct effects of at most 0.06, against 0.49 to
  1.96 for the name movers. No unnamed head of these layers is strong enough to be a fair comparison on this task.

## 2026-12-23 — ADR-0049 run record: most dictionary features track neither the token nor the position, and two runs were not seeded

<!-- manifest: results/sae_features.json -->
<!-- manifest: results/sae_fidelity.json -->
<!-- manifest: results/history/sae_fidelity_pre_seedfix.json -->

Both runs from commit `4cdbeca`, clean tree, CPU of a Kaggle machine; the source checkpoints were checked by
hash first.

- **ADR-0049: both verdicts FAIL.** At most 8% of the live features of any model are explained by the token or
  the position, against the 50% required, and the principal components do better on all three models (20% to
  50%). As the ADR says, this is not "uninterpretable": a feature that follows a relation between positions
  scores low here by construction.
- **A seeding bug, the same as on 2026-11-12.** The modules of ADR-0045 and ADR-0049 drew the dictionary's weights
  before setting any seed, so "SAE seed 42" in their manifests was not true. The published ADR-0045 numbers were
  affected. One shared function now seeds first, with a test that disturbs the random stream; no threshold
  or rule changed.
- **How it was found.** The first ADR-0049 run had 20 and 23 silent features on two models where ADR-0043 had
  reported few dead ones. That run is discarded; its verdicts were also FAIL and FAIL.
- **ADR-0045 re-run: both verdicts still PASS**, loss recovered 0.997, 0.995 and 1.000. The old manifest is kept as
  `results/history/sae_fidelity_pre_seedfix.json`.
- **What the discarded run suggests.** With other initial weights, about a third of the features fell silent even
  with restarts, more than the 25% that ADR-0036 allows. ADR-0043 passed on every seed it tried; those seeds
  may have been kind. This is an observation from a discarded run, not a verdict.

## 2026-12-23 — ADR-0050 run record: with enough weight decay the capstone learns both tasks

<!-- manifest: results/capstone_wd10_joint.json -->
<!-- manifest: results/capstone_wd01_solo.json -->
<!-- manifest: results/capstone_wd10_solo.json -->
<!-- manifest: results/capstone_20k.json -->

Three arms on a Kaggle GPU from commit `698f6c0`, clean tree, about ten and a half hours in all.

| Arm | Weight decay | Held-out addition, seeds 0, 1, 2 |
|---|---|---|
| joint (published run) | 0.1 | 0.1478, 0.2103, 0.1517 |
| joint | 1.0 | 0.9957, 0.9953, 0.9953 |
| addition only | 0.1 | 0.9908, 0.9941, 0.9952 |
| addition only (control) | 1.0 | 0.9992, 0.9996, 0.9996 |

- **Both verdicts PASS, 3 of 3 seeds each.** Raising the weight decay is enough, and so is removing the second
  task. The control generalizes, so the budget was long enough.
- **What it means.** Neither cause acts alone: the published run failed because it had weak weight decay *and* a
  second task. Joint, 1.0 also copies as well as the task allows (0.504).
- **What I expected and did not get.** ADR-0050 argued that 0.1 decays too slowly to generalize within the run.
  Addition alone generalizes at 0.1, so that argument is wrong as stated.
- **What it does not show.** Why the second task gets in the way. Joint, 1.0 generalizes with 37 to 39 of 56
  frequencies holding the energy, dense by the criterion of Rung 2. The two tasks share token ids, so
  that embedding also serves the copying task and the reading is not comparable with Rung 2.
- **What changes in the record.** "The joint model memorizes" was true of one configuration, not of joint
  training.

## 2026-12-23 — ADR-0051 run record: the content copy uses a circuit the account did not contain

<!-- manifest: results/copy_channels.json -->

Run from a clean clone of `698f6c0` on the three published checkpoints, CPU.

- **Both verdicts FAIL.** The account allowed relays (key and value) and pointers (query). Seeds 0 and 1
  are relays, as predicted. Seed 2 was predicted to be a pointer and is neither: with layer 1 kept in the
  key alone accuracy is 0.951, and without it 0.077.
- **What the numbers say, without a verdict.** Seed 2 composes through the key, which is how the
  textbook induction head works.
- **The "K-composition score" was misnamed.** It asks whether a layer-1 head attends, *from the query*, to
  the previous occurrence while a layer-2 head attends to the next position. That is the signature of
  composition through the query. On the older pointer model it reads 0.71, and on seed 2, which composes
  through the key, 0.13. The rule of ADR-0033 could therefore confirm only a pointer. The metric keeps its
  key in the manifests; its documentation is corrected.
- **Where the wrong account came from.** It was developed, as declared, on three older checkpoints: one
  pointer and two relays. Three models were too few to list the mechanisms.
- **What does not change:** the verdicts of ADR-0033 stay NEGATIVE. The open question of Rung 1b, what
  the "distributed groups" compute, now has a descriptive answer.

## 2026-12-23 — The paper contradicted its own figure, and other sentences the checks could not read

<!-- manifest: results/grokking_key_frequencies.json -->

The seventeenth audit. Every automatic check was green. It read the prose against the figures, the code
and the cited papers.

1. **Frequency ablation, Rung 2.** The paper, an essay and the writeup said that keeping the top 20
   frequencies drops accuracy to chance. The published figure shows about 1.0 from ten on. The sentence
   dated from the "dense" verdict and had been reinterpreted instead of re-measured. Measured now on
   all six checkpoints: the key frequencies alone give 0.98 to 1.00 on the Nanda protocol and 0.70 to
   0.99 on this repository's; without them accuracy is about 0.02 at most.
2. **The sparsity rule.** CONTEXT, the writeup and the essay gave it as "fewer than P/2". That is 56.5 of
   56 frequencies and would pass everything, the dense capstone included. The code has always used a
   quarter. No verdict changes.
3. **The retune probes.** The paper said two arms resumed from a trained checkpoint and "falsified" two
   explanations. They were 500 steps from scratch, one seed, with induction at chance in every arm. They
   falsify nothing; the claim is withdrawn and ADR-0050 asks the question properly.
4. **The induction "plateau" of the capstone.** 0.5034 was called structural and the solution "stuck". It
   is the ceiling: only the second half of each sequence can be predicted.
5. **GPT-2 ablations.** "Did not reproduce" was the wrong reading. Wang et al. report a 5% drop after
   removing the name movers; ADR-0034 asked for 30%. The FAILs stand.
6. **"A PCA of the same size", Rung 5.** It had 13 to 16 components against 64 features.
7. **The bibliography.** Wrong authors for Wang et al. and for Zhang and Nanda, a wrong arXiv identifier,
   wrong titles, path patching credited to the wrong paper, and two papers cited for a claim they do not
   make. The code and two notes credited the composition score to a "Nanda and Jacobsen 2023" that arXiv does
   not have; the reference is removed. `check-refs` tests that keys exist, not that entries are true.
8. **The paper's date.** It carried version 3.7.0 without the results of ADR-0044 to ADR-0048.
9. **A figure caption, Rung 3.** It said that rare features "each get one" dimension. They share.
10. **A vault note** said that the QK and OV circuits of a head are trained independently. They are
    analysed separately and trained together.
11. **Front matter.** Three exercises or notes had a broken state field that the vault check accepted.

**What changed besides the sentences:** most numbers are now stated in one place and linked from the
others, because the same number in a dozen files is how a retracted reading survived. The vault check now
rejects unknown states.

## 2026-12-22 — ADR-0048 run record: with the sign fixed, the name movers' direct effect is compensated downstream, on seeds not used before

<!-- manifest: results/gpt2_selfrepair_adr0048.json -->

Run from a clean tree of `cf5ce10`, seeds 3 to 5, 15 heads, about ten minutes on CPU. It was run
twice: the first run, from a tree with unrelated uncommitted edits, gave the same numbers to the
last digit and was discarded because its manifest said `git_dirty: true`.

- **Verdict PASS.** g(name movers) = 0.86 against the ≥ 0.5 required; the margin over the 12 control
  heads is 1.48 against the 0.25 required; the rule also held on each seed alone.
- **Why a new ADR and new seeds.** ADR-0046's defect was a sign convention. Recomputing the corrected
  statistic on its own manifest gives 0.85, but the sign had been chosen after reading those
  numbers, so that figure is not a verdict. ADR-0048 fixed the statistic first and measured seeds
  3 to 5.
- **What it shows and does not.** Compensation exists on this task: the full-network effect of the
  three heads is a small fraction of their direct effect, and L9H6's has the opposite sign. Where
  the compensation comes from is ADR-0042's question, not this one.
- **What was not changed:** ADR-0046's manifest and its FAIL, which stay as the record of the
  defective rule.

## 2026-12-21 — ADR-0045 run record: the 64-feature SAE preserves the model's behaviour and beats a PCA of the same size

<!-- manifest: results/sae_fidelity.json -->

Run from a clean clone of `eabb499` on CPU, about 45 minutes for three SAEs.

- **Both verdicts PASS.** Loss recovered is at least 0.99 on every source model against the 0.95
  required, and the SAE beats the PCA on 3 of 3 against the 2 of 3 required.
- **What it adds:** the Rung 5 record had variance explained and sparsity but no measure of
  behaviour and no baseline; the 99.998% variance figure is now backed by the model's own loss.
- **What it does not add:** nothing about the meaning of the features, and one SAE seed only.
- **Process note:** the first launch ran beside another job and the machine paged heavily; the
  results do not depend on timing.

## 2026-12-21 — ADR-0047 run record: the joint capstone model memorizes modular addition

<!-- manifest: results/capstone_memorization.json -->

The twenty committed checkpoints of each seed of the 20000-step capstone run, evaluated on the
modular training and held-out equations. Run on the committed tree (`git_dirty: false`), CPU, under two
minutes.

- **Verdict PASS, 3 of 3 seeds.** Training accuracy reaches 0.99 by step 2000 and is 1.00 at step
  20000; held-out accuracy rises slowly to 0.15, 0.21 and 0.15.
- **The instrument gate held:** the held-out accuracy measured here equals the manifest's
  `final_modular_acc` of every seed.
- **What changes in the record:** the dissociation was described as modular addition not forming. It
  forms as a lookup of the training equations and does not generalize, which is what the solo run
  also did for thousands of steps before it grokked. The earlier phrase is replaced in the status
  table. The Fourier reading (dense under the energy criterion) is unchanged.
- **What it does not say:** why. The joint run used weight decay 0.1 and the grokking protocol 1.0;
  that is a hypothesis for a later ADR, not a finding.

## 2026-12-21 — ADR-0046 run record: the pre-registered self-repair statistic has the wrong sign for a negative direct effect

<!-- manifest: results/gpt2_selfrepair.json -->

Run from a clean clone of `eabb499`, three seeds, 15 heads, about ten minutes on CPU.

- **Verdict FAIL as written.** f(name movers) = -0.85 against the ≥ 0.5 the ADR required.
- **The defect is in the pre-registration, not in the run.** f is signed by the direct effect, which
  is negative for a name mover; the ADR's own reading ("f > 0 means compensation") assumed the
  opposite. The controls' f is large because their direct effects are almost zero. The check that
  would have caught it was one line of arithmetic on ADR-0042's existing numbers, and was not done.
- **What the numbers say anyway** is in the Rung 7 page, labelled as descriptive: the total effect
  of the three heads together is about 15% of their direct effect, and L9H6's has the opposite
  sign. This is not a verdict.
- **What was not changed:** the threshold, the statistic and the verdict. A corrected rule needs a
  new ADR and a new run.

## 2026-12-21 — ADR-0044 run record: restricted loss does not lead validation loss on any seed

<!-- manifest: results/grokking_progress_p113.json -->

The Rung 2 progress measure asked for by ADR-0044, run from a clean clone of `c5f8910` on CPU,
three seeds, 15000 epochs each.

- **Verdict FAIL, 0 of 3 seeds.** The restricted loss halves 300 to 900 epochs after the validation
  loss; the excluded loss reaches 10 times the training loss on one seed of three.
- **What was not a problem:** the run is a prefix of the Nanda schedule (constant learning rate), all
  three seeds reached validation accuracy 0.99 well inside the budget, and the manifest is clean.
- **What it says about the pre-registration:** the criterion compares each loss with its own value
  at the end of memorization, which favours a curve that starts high. It was fixed before the run
  and is not changed. Rung 2's verdict is about the final model and is unaffected.
- **Cost:** two processes in parallel thrashed this machine's memory; run one after another each
  seed took about 40 to 100 minutes.

## 2026-12-12 — A clean clone could not record a clean run, and one public number had no manifest

The sixteenth audit, run on the `v3.4.1` tree while re-running experiments.

- **The lock file dirtied every clean clone.** `pyproject.toml` said 3.4.1 and `uv.lock` still the
  previous version, so the first `uv run` rewrote it and the manifest recorded `git_dirty: true`.
  Anybody reproducing a number would have produced unusable evidence. The lock is in sync and the
  gate now runs `uv sync --locked`, which fails when it drifts.
- **The pentagon geometry had no manifest.** RESULTS quoted its gaps and standard deviations from a
  run of 2026-08-06, before the seeding fix, and an entry below said it had not been re-run.
  `verify-claims` could not see it: an untagged number is invisible to it. Re-run on three seeds
  (`results/exp3_pentagon.json`): the sparse-regime pentagon holds, the dense-regime statement
  ("4 of 5 represented at sparsity 0.2 to 0.5") was wrong and is retracted.
  <!-- manifest: results/exp3_pentagon.json -->
- **Strict typing was advertised and not enforced.** `mypy --strict` reported over 200 errors in a
  step that could not fail the gate. `src/` now passes it and the step is blocking. One error was a
  real bug: a branch of `neuron_ablation.py` read an attribute the model does not have.
- **A skill-tree entry had aged.** The multi-seed runner was described as wired into three of five
  experiments; it is wired into all five.

## 2026-12-12 — ADR-0043 run record: with dead-feature resampling the 64-feature dictionary passes on all three source models

<!-- manifest: results/exp5_sae_n64.json -->
<!-- manifest: results/exp5_sae_n64_m1.json -->
<!-- manifest: results/exp5_sae_n64_s43_m1.json -->
<!-- manifest: results/exp5_sae_n64_s44_m1.json -->
<!-- manifest: results/exp5_sae_n64_m2.json -->
<!-- manifest: results/exp5_sae_n64_m1_r200.json -->
<!-- manifest: results/exp5_sae_n64_s43_m1_r200.json -->
<!-- manifest: results/exp5_sae_n64_s44_m1_r200.json -->
<!-- manifest: results/exp5_sae_n64_r200.json -->
<!-- manifest: results/exp5_sae_n64_m2_r200.json -->

A run record. [ADR-0043](../docs/adr/0043-sae-dead-feature-resampling.md) was committed before the
resampling code existed. **PASS**: with resampling, source model 1 passes on SAE seeds 42, 43 and 44
(12.5%, 7.8%, 6.2% dead) and models 0 and 2 still pass (3.1%, 1.6%).

**What it changes.** ADR-0041's "the size that works depends on the model" holds only without
resampling. The same run shows that without it model 1 passes on SAE seed 43 (23.4%) and fails on
42 and 44 (32.8%, 26.6%): that model sits at the ceiling, and its ADR-0041 verdict depended on the
SAE seed too. ADR-0043 said a PASS would not be attributable to resampling if model 1 also passed
without it on both extra seeds; it passed on one.

**What it does not show.** Sizes above 64, other schedules, or that the features mean anything.

## 2026-12-12 — ADR-0042 run record: the negative and backup name movers account for L9H6's two verdicts

<!-- manifest: results/gpt2_l9h6_paths.json -->

A run record. [ADR-0042](../docs/adr/0042-gpt2-l9h6-direct-vs-indirect.md) was committed before the
experiment module existed. **PASS**: the direct path of L9H6 lowers the logit difference by 0.642,
the whole network raises it by 0.267, and the eight named receivers, one edge at a time, account for
0.928 of the 0.909 between them. All 24 later heads together give 1.216 and the other paths push back
by 0.307, so the edges do not add exactly and the share above 1 is not a precision claim.

**What it changes.** The Rung 6 page and RESULTS said the difference between ADR-0035 and ADR-0040 on
L9H6 was not explained.

**What it does not show.** How the receiving heads compute what they do, or anything beyond this task
and corruption.

**A first run was thrown away.** It was recorded `git_dirty: true`: `uv.lock` still carried the
previous project version, so the first `uv run` in a clean clone rewrote it (see the audit below).

## 2026-12-11 — ADR-0041 run record: the 64-feature dictionary passes on two source models of three, so "robust" is withdrawn

<!-- manifest: results/exp5_sae_n64_m1.json -->
<!-- manifest: results/exp5_sae_n128_m1.json -->
<!-- manifest: results/exp5_sae_n256_m1.json -->
<!-- manifest: results/exp5_sae_n64_m2.json -->
<!-- manifest: results/exp5_sae_n128_m2.json -->
<!-- manifest: results/exp5_sae_n256_m2.json -->

A run record, and a narrowing. [ADR-0041](../docs/adr/0041-sae-sweep-checkpoints.md) was committed
before any SAE was trained on the checkpoints of model seeds 1 and 2. The 64-feature dictionary
**passes on model 2 (1.6% dead) and fails on model 1 (32.8% dead)**, against 18.8% and a pass on
model 0; 128 features pass only on model 2 (7.8% dead) and 256 fail on all three. On model 1 no size
passes, so the sweep as a whole fails there. The dead-feature rate still rises with the size on every
model; the level does not transfer. All six manifests are from a clean clone (commit ab0a719,
`git_dirty: false`), CPU, one SAE seed each.

**What it changes.** ADR-0038 called the 64-feature result robust across SAE seeds, and several
documents repeated "one checkpoint" as the only limit. The seeds were the wrong axis: they vary the
dictionary, not the model it reads. The README, RESULTS, the researcher and hiring pages, the Rung 5
page, the paper and the model card now say that the size that works depends on the source model.

**What it does not show.** Three models of one training run, one task, one SAE seed on each new
model, and no 512 reference on them. Why model 1 has more dead features is not tested.

## 2026-12-11 — The record had not followed the experiments: a contradiction, a paper without Pythia, and a ratchet that missed it

<!-- manifest: results/pythia_ablation.json -->

The fifteenth audit, run on the `v3.3.0` tree by reading the record against the manifests and the
open items of the previous plan. Nothing was wrong with a measurement; the documents lagged.

- **A sentence that contradicted its own row.** `docs/for-researchers.md` said of the Pythia-70m
  head "one training run, no ablation" in the row that reports the ablation (ADR-0039), inside an
  unbalanced bracket. The ratchet of 2026-12-10 listed "no causal test", not "no ablation", so it
  passed. The sentence is gone and `docs_audit.py` now lists it.
- **A paper that stopped at GPT-2.** `main.tex` never mentioned Pythia-70m (ADR-0037, ADR-0039),
  and its limitations said attribution patching was "not implemented". The writeup of the
  capstone mentioned neither GPT-2 nor Pythia, and the model card neither Pythia nor any Rung 6.
  Each now has its section, every number tagged with a manifest.
- **A reference that did not support its sentence.** The paper cited Makelov et al. (2023), a
  paper about subspace-projection illusions, for the failure modes of attribution patching. The
  method and its failure modes are now cited to Kramár et al. (2024, AtP*).
- **A promised entry that was never written.** The plan of v3.3 said it would add an audit entry
  for its record sweep; this is it.

What changed: the sentences and sections above, the ratchet entry, and Rung 6 itself
(ADR-0040, see the run record of the same day). The trend: the audits no longer find wrong
numbers (the manifests and `docs-audit` catch those); they find documents that stopped being
updated when a new rung landed. The cheapest fix is to treat "which documents mention this rung"
as part of the definition of done, and `docs-audit` does not yet check it.

## 2026-12-11 — ADR-0040 run record: attribution patching ranks GPT-2's heads like exact patching; the first manifest was dirty and was thrown away

<!-- manifest: results/gpt2_atp.json -->

A run record. [ADR-0040](../docs/adr/0040-gpt2-attribution-patching.md) was committed before the
module. **PASS**: over 144 heads the rank correlation between the first-order estimate and exact
activation patching is 0.964 ± 0.009 (three seeds), nine to ten of the ten heads with the largest
fall are shared, and two of the three name movers are in the estimate's top 10 (L9H9 at rank 4,
L10H0 at 6 or 7). L9H6 is at rank 142 of 144 under both measures, although stage 8 of ADR-0035
ranks it second by one-hop direct effect; the run does not explain that gap and says so. The
estimate costs 2.3% of the exact measurement. CPU, clean clone of commit 82f97ad, `git_dirty:
false`.

**What went wrong first.** The first complete run wrote its manifest with `git_dirty: true`: I had
told the run to log into the clone (`tee /work/atp.log`), and that untracked file counted as drift.
The numbers were identical, the manifest was unusable as evidence by this repository's own rule, and
it was deleted and the run repeated with the log outside the clone. The same review found that a
NaN would have been reported as a FAIL (the lesson of ADR-0039 two days earlier); `verdict` now
raises on a non-finite measurement, with a test.

**Addendum (2026-12-12).** The run was repeated from a clean clone with `--heads` to draw the
estimate against the exact values: same verdict and metrics. It shows what the ranks hid: patching
L9H6 raises the logit difference (0.27 exactly, 0.23 estimated), the opposite sign to the other two
name movers. The record also still called attribution patching "not implemented" or "removed" in the
skill tree, the capstone plan pages, the writeup and the Phase 4 note after v3.4.0; the fifteenth
audit missed them. They are corrected and ratcheted.

<!-- manifest: results/gpt2_atp_heads.json -->

**What it does not show.** One model, one task, one corruption; a linear estimate that agrees here
is not shown to agree where attention saturates. Not ACDC: no edges, no pruning. The pass rule's
second criterion (name movers in the top 10) is the weaker of the two: the estimate misses L9H6,
and so does the exact measurement.

## 2026-12-10 — ADR-0039 run record: the Pythia-70m induction head is causally used; the first two remote runs were thrown away

<!-- manifest: results/pythia_ablation.json -->

A run record, with two failures of the instrument on the way. [ADR-0039](../docs/adr/0039-pythia-induction-head-ablation.md)
was committed before the module. **Both checkpoints PASS**: mean-ablating L3H6 at step 1000 lowers
the in-context gain by 0.6145 (random heads: 95th percentile 0.0114); mean-ablating L3H1 at step
143000 lowers it by 0.1262 (random heads: 0.0806). The run was on a Kaggle T4 from tag
`v3.3.0-rc3` (commit 353e27a, clean tree); its unablated gains match the CPU run of ADR-0037 to
three decimals, and so do the weight commits.

**What went wrong first.**

1. The first Kaggle kernel (tag `v3.3.0-rc1`) stopped in its first cell: an f-string split over
   two lines by the script that wrote the notebook. The notebook check validated branches, flags
   and paths, but never parsed the cells. It now compiles every code cell (`kaggle_run.py`, with a
   test), and the old notebook fails it.
2. The second (tag `v3.3.0-rc2`) completed, and its manifest said **FAIL** at step 143000. Every
   number of that checkpoint was NaN. Kaggle's transformers loads Pythia in its stored dtype,
   float16, where the final checkpoint overflows; the local version loads float32. A NaN compared
   with a threshold is false, so a broken measurement looked like a negative result. That manifest
   was not committed. The loader now asks for float32 explicitly and takes the weight commit from
   the Hub (that version also left `_commit_hash` unset), and the verdict raises on a non-finite
   input instead of returning FAIL. The step 1000 numbers of that run agreed with the recorded
   ones to three decimals.

**What it does not show.** One training run. A pass says the head is used, not that it is the
only head that is: at step 143000 the zero-ablation fall (0.1959) is larger than the mean-ablation
one, and random heads reach 0.08, so the gain is spread over more heads by then.

## 2026-12-08 — ADR-0038 run record: the sweep verdicts hold on three SAE seeds

<!-- manifest: results/exp5_sae_n64.json -->
<!-- manifest: results/exp5_sae_n128.json -->
<!-- manifest: results/exp5_sae_n256.json -->
<!-- manifest: results/exp5_sae_n64_s43.json -->
<!-- manifest: results/exp5_sae_n64_s44.json -->
<!-- manifest: results/exp5_sae_n128_s43.json -->
<!-- manifest: results/exp5_sae_n128_s44.json -->
<!-- manifest: results/exp5_sae_n256_s43.json -->
<!-- manifest: results/exp5_sae_n256_s44.json -->

A run record, not a new audit. [ADR-0038](../docs/adr/0038-sae-sweep-seeds.md) added SAE seeds 43
and 44 to the ADR-0036 sweep and was committed before them. **64 features: robust PASS** (dead
rate 18.8%, 17.2%, 14.1% on seeds 42, 43, 44). **128 and 256 features: FAIL on all three seeds**
(30.5%, 32.0%, 34.4% and 53.9%, 52.0%, 52.3%). The "one seed" caveat of the 2026-12-07 entry below
no longer applies; the single source checkpoint still does. The new seeds ran on a CPU-only PyTorch
build in a fresh container (commit 106ce63, clean tree).

## 2026-12-08 — ADR-0037 run record: the induction head of Pythia-70m appears between steps 512 and 1000

<!-- manifest: results/pythia_formation.json -->

A run record, not a new audit. [ADR-0037](../docs/adr/0037-pythia-induction-formation.md) was
committed before the experiment module existed. **Formation: PASS** and **content-based: PASS**, on
all three sequence seeds. Means over the three seeds:

| Training step | Mass, fixed distance | Mass, variable distance (same head) | In-context gain (nats) |
|---|---|---|---|
| 512 | 0.020 | 0.032 | 0.03 |
| 1000 | 0.951 | 0.924 | 9.55 |
| 16000 | 0.906 | 0.676 | 11.38 |
| 143000 | 0.843 | 0.827 | 9.60 |

At step 512 no head of the 48 holds more than 0.020 of its attention on the induction key; at step
1000 one head (L3H6) holds 0.951, and the same head holds 0.924 on repeats at varying distances.
This is the opposite of Rung 1, whose small model copied by a fixed offset.

**What it does not show.** One model and one training run: the seeds vary the sequences, not the
training. Attention patterns and a loss, no ablation, so nothing causal. The listed checkpoints
leave the interval from 512 to 1000 unresolved. The variable-distance mass is not monotone (0.676
at step 16000) and the highest-scoring head changes from L3H6 to L3H1 by step 33000; neither was
part of a verdict and neither is explained here. The forward passes run in chunks of ten sequences
(memory), which leaves the measures' definitions unchanged.

## 2026-12-07 — ADR-0036 run record: a 64-feature dictionary passes, 128 and 256 fail

<!-- manifest: results/exp5_sae_n64.json -->
<!-- manifest: results/exp5_sae_n128.json -->
<!-- manifest: results/exp5_sae_n256.json -->

This is the run record [ADR-0036](../docs/adr/0036-sae-dictionary-size-sweep.md) promised, not a new
audit, so the count of audits above does not change. Thresholds were frozen on 2026-12-06 and
not touched after: dead-feature rate at most 25%, FVE at least 0.99, L0 at most 32.

- **64 features: PASS.** 18.8% of the features never fire, FVE 0.99998, L0 13.37.
- **128 features: FAIL on the dead rate** (30.5%; FVE 0.99998, L0 15.85).
- **256 features: FAIL on the dead rate** (53.9%; FVE 0.99998, L0 18.84).

The sweep verdict is PASS because one size passes. The dead rate rises at every step from 64 to
the 512 reference (65.6%), and L0 moves only from 13 to 19. The Rung 5 explanation, that the 512
dictionary was too wide, survived a test that could have refuted it.

**What it does not show.** It is one SAE seed on one checkpoint. The 64-feature dictionary is as
wide as the 64-dimensional stream, so passing says that few directions describe the stream, not
that it is in superposition. Nothing here says the features mean anything. The runs were made in a
container on a loaded host, with the thread count lowered after the first size had run (6 instead of the
default), so the numbers are not claimed bit-identical across sizes; the manifests record the device
and the commit (b9d6af3, clean tree).

## 2026-12-06 — The record contradicted itself after v3.0.0: moved links, a rule stated three ways, and checks that were not what the documents said

The fourteenth audit, and the second to audit the repository's own documentation. Two
read-only passes (documents, then code and CI) were run on the tagged `v3.0.0` tree. Nothing
was wrong with a measurement; the record disagreed with itself.

- **Links that outlived a move.** The Ledger was split from `RESULTS.md` on 2026-11-21, and
  about fifteen documents still sent the reader of "Honesty Ledger" to `RESULTS.md`, where
  there is now only a pointer. The paper abstract did the same.
- **A closed issue described as open.** Issue #168 was descoped on 2026-11-20, and six
  documents (the researcher page, RESULTS, the paper, the capstone checklist, an essay and the
  Rung 2 page) still called it open or scheduled.
- **Rung pages that predated their own results.** Rung 5 said the dictionary was too small and
  the activations not sparse (L0 = 136); the measurement says the opposite (3.7% active,
  66% of features dead, dictionary too wide). Rung 4 said path patching was "validated by unit
  tests only" in the paragraph that reports it running end to end. Rung 7 said mean ablation
  and path patching "have not been run" a day after ADR-0035 ran them. Rung 1 quoted
  K-composition scores that exist only in the pre-seed-fix manifest.
- **One rule, three statements.** The skill tree let an assistant-written exercise and proof
  turn a skill `[x]`; the hiring page and the your-turn page said a skill counts only with the
  owner's own solution; and the hiring page said every note carries an `authorship` field when
  nine of 61 exercises and proofs did. No file carried `user` or `co`. Six skills and nine
  checklist lines rested only on `claude` files.
- **Checks that were not what the text said.** `.woodpecker/ci.yml` and `CLAUDE.md` said a
  commit-msg hook enforces messages; none existed in the checkout. `make ci-check` skipped
  `src.results verify`, the paper build and markdown lint, and ran an unpinned commitlint that
  could not load its own config. The paper said the build fails on any untagged number; neither
  check parses free prose. `set_seed` set `PYTHONHASHSEED` as if it fixed the running
  process's hash order.
- **Dead and duplicated code.** `_same_commit` existed three times (one unused), a device
  helper twice, two W&B helpers and a standardisation function were never called, and two
  functions both named `analyze_fourier_sparsity` measured different things.

**What changed.** The links, the #168 wording and the rung pages were corrected, and the
retracted sentences were added to the `docs_audit` ratchet. One authorship rule now lives in
the skill tree, the six skills went back to `[~]`, and `check_vault.py` validates the label
and, with `--require-authorship`, demands it. The hook exists (`make hooks`), `make ci-check`
runs the pipeline's steps, the duplicates were merged, and the progress log was archived and
replaced by a one-table journal. The `PYTHONHASHSEED` line stays, with a comment that says what
it does (child processes only).

**What this does not fix.** The labels on the 52 unlabelled exercises and proofs are the
repository owner's to give, one by one, and are not guessed; until then the check only counts
them. The package version still reads 2.0.0 until the next release.

## 2026-11-21 — ADR-0035 run record: two stages FAIL, one PASSES, and two runs were thrown away

<!-- manifest: results/gpt2_small_stage6.json -->
<!-- manifest: results/gpt2_small_stage7.json -->
<!-- manifest: results/gpt2_small_stage8.json -->

This is the run record the pre-registration promised ([ADR-0035](../docs/adr/0035-gpt2-mean-ablation-and-direct-path-patching.md)), not a new audit, so the count of audits above does not change. It lists every stage with its outcome, FAILs included, and what was discarded.

- **Stage 6 (mean ablation of L5H5 and L6H9): FAIL.** The in-context gain falls by 0.0078, the criterion is 10% and above the 95th percentile of 20 random pairs (0.0055). The fall is small whichever way the heads are removed, which keeps the redundancy reading of stage 3.
- **Stage 7 (mean ablation of L9H6, L9H9, L10H0): FAIL.** The logit difference falls by 0.1279, the criterion is 30% and above the 95th percentile of random triples (0.2206). Mean ablation, the method the paper used, does not change the stage 5 conclusion.
- **Stage 8 (one-hop path patching): PASS.** L9H9, L9H6 and L10H0 are ranked first, second and third by direct effect on every seed, and the two heads the paper reports as pushing against the correct name have negative effects. The criterion was met on every seed, not on average.

**What was thrown away, and why.** The first attempt was killed twice for memory before it wrote a manifest; its partial numbers were never recorded and are not cited. Two more were destroyed with their containers by an unrelated cleanup on the same machine. A fourth finished but wrote its manifests from a container without a git checkout (`git_sha` unknown, `git_dirty` true), which the repository's own rule treats as unusable evidence; they were discarded, not edited. The three manifests cited here come from a fifth run in a clean clone of commit 568747b and, because the computation is deterministic, agree with the discarded ones to every digit shown. The tool change that made this possible is small: `run_adr0035` now saves one file per finished seed and resumes from them.

**What this does and does not show.** The direct path localises the name movers, and the ablations do not. That is consistent with other heads taking over when the name movers are removed, but this run did not test for it, so it remains a reading. No claim about the full indirect-object circuit is made.

## 2026-11-17 — The record described models it never trained, and a rule nobody enforced

The thirteenth audit, and the first to audit the repository's *own documentation of
itself* rather than a result. It started from one question: does every sentence a
visitor reads match a manifest, and does every checked box have the evidence its own
rule demands?

**What was broken.**

1. **The model card described models this repository never trained.** It said
   "~1–50M parameters", "BPE for natural-text experiments", "English", and a "Synthetic
   IOI" Rung 4. The manifests say 120 to 4,259,584 parameters, integer token ids and no
   text at all, and a Rung 4 that analyses Rung 1's own checkpoint. It was rewritten from
   the manifests, and the false phrases joined the `docs-audit` ratchet.
2. **The skill tree's rule was written and never checked.** "Check a skill only when an
   exercise **and** a proof demonstrate it." Eighty-five checked items linked neither or
   one of the two: 32 of 44 skill-tree entries, a Phase 3 with eight checked skills and
   one proof, and checklists that ticked tools the repository had descoped or never used
   (TransformerLens, SAELens, nnsight, attribution patching) and a top-p sampler that was
   never implemented. `make vault-check` now enforces the rule. Of the 85: 32 linked to
   exercises and proofs that already existed, 22 became `[~]` (studied, not verified), 11
   became `[-]` (descoped, with a reason), and the rest cite the manifest or deliverable
   that already backed them. Exercises and proofs written afterwards to close gaps are
   marked `authorship: claude`: they show a skill is demonstrated and checkable, not that
   the repository owner reconstructed it from memory.
3. **Two defects in code that nothing published used**, found by writing the exercises
   whose tests then failed on the old code: the BPE tokenizer silently dropped newlines,
   tabs and repeated or trailing spaces, so `decode(encode(text))` was not `text`; and
   `roc_auc_score` ranked tied scores in the order they appeared, so a constant scorer
   got an AUC of 1.0 or 0.0 instead of 0.5.
4. **The seeding defect of the 2026-11-12 audit was documented but not fixed.** It is
   fixed now in `exp1`, `exp3` and `exp4` (see that entry's addendum).

**What it changes.** The model card, the README, the vault home, the descope register and
`results/INDEX.md` now say what the manifests say. Process documents (the micro-phase
roadmaps and ledger ADRs) moved to `archive/process/`, where they are marked as history.

**What it does not change.** No published number moved: none of the defects touched a
manifest. The two code defects are in functions no experiment calls.

## 2026-11-12 — The run seed did not pin the model's initial weights: two commands of one configuration disagreed

The twelfth audit, and the first one about *what a seed means* rather than
about a number being wrong: it found that the run seed `exp3` reports does
not determine the model that run starts from — and that
two commands differing only in which rung code path they take had been
published side by side as if they measured the same thing.

**What was broken.** In `exp3`, the model is constructed **before**
`train_autoencoder` calls `set_seed(seed)` — the seeding happens inside the
training function, one line after the weights have already been drawn. The data
is pinned (the dataset has its own `np.random.default_rng(seed)`), and the
training is pinned, but the **initialization is not**: the weights come from
whatever ambient torch RNG state happened to be at construction time. So a
"seed" pins the data and the batch order, but not the starting point of the
trajectory.

**How it was found.** The Rung 3 sweep manifest and the Rung 3 single-sparsity
manifest record **the same nominal configuration** — sparsity 0.01, epochs 600,
8000 samples, batch 512, lr 0.01, seeds 0, 1, 2 — and they disagree:
`results/exp3_superposition.json` says `n_represented` = 19.67 ± 0.47, while
`results/exp3_superposition_sweep.json` says 20.00 ± 0.00 for the same level.
Two commands that differ only in which code path they take should not report
different answers for one configuration.

**Why they disagree, measured rather than argued.** The two code paths build
the model at different points in the ambient RNG stream, so they start from
different weights:

- the **single-sparsity** path calls `set_seed(args.seed)` once in `main()`,
  before the per-seed loop: the first seed's model is built from that pinned
  state, and each later seed's model is built after the previous seed's
  training has consumed the ambient stream;
- the **sweep** path builds nine models per seed, one per sparsity level, so
  the model at sparsity 0.01 (the sixth level) is built after five trainings
  have consumed the stream — a different position in it, and therefore
  different initial weights, than the single-sparsity path's.

Reconstructing both positions end to end reproduces both numbers exactly: the
single-sparsity position gives 19/20 and the sweep position gives 20/20 at
sparsity 0.01, seed 0. The mechanism is confirmed, not inferred.

**How far the defect reaches, also measured.** The initialization never
depends on the per-seed value at all: a fresh process starts from the state
`main()` sets once with `set_seed(args.seed)`, so seed 0 alone and seed 1
alone build **identical** initial weights (`fcea0c2b467a6709`). What varies
is the position in the sequence: seed 1 after seed 0 starts from
`0ae834eafda3d9c0`. So "seed N" determines a run's *data* and *batch order*
but not its starting point — which is why `--seeds 1` alone happens to land
on 20/20 (the same saturated value the manifest records for seed 1) while
starting from different weights than seed 1 in a multi-seed run.

**What it changes.** The Rung 3 sweep table is now published from the sweep
manifest (mean ± std over three seeds, and the per-seed range at the two
sparsest levels), instead of from a single untracked run — the sweep's numbers
are now the record, and the audit's number check polices them (the table's
exemption from that check is gone, and a test fails if a number in it stops
matching the manifest). The paper's sweep paragraph and the Rung 3 portfolio
page carry the same manifest-backed numbers.

**What it does not change.** The phase transition itself: **10/20 at sparsity
0.5 rising to 20/20 by sparsity 0.05**, reproduced by the three-seed sweep.
No threshold, budget, seed or decision rule changed, and no number was
re-tuned after seeing the data. The published 19.67 ± 0.47 for the
single-sparsity manifest is **not** retracted — it is exactly what that run
measured, and it is still what that manifest says. What changes is that the
repository now knows *why* it cannot be compared with the sweep's 20.00 ± 0.00
at the same nominal configuration, and the extreme-sparsity "capacity limit"
is quoted as a three-seed mean ± spread (17.00 ± 0.82 at sparsity 0.001)
rather than as one seed's 16/20.

**What is reproducible, measured.** Each path reproduces **its own** manifest
exactly, which is why this was never caught: re-running the single-sparsity
command reproduces its per-seed `n_represented` values (19, 20, 20) to the
digit, and re-running the sweep reproduces the tracked sweep's seed-0 row on
all 27 recorded fields to eight decimals. The defect is therefore not
non-determinism — it is that **two different commands that differ only in
which rung's code path they take were published as if they measured the same
thing**. The numbers were always reproducible; what was wrong was the
comparison between them.

**What it does not change either.** No other experiment's published number
moves, and the scoping was checked rather than assumed: `exp2` and `exp5` seed
**before** constructing their model, so their seeds are pinned; `exp1` and
`exp4` construct theirs before the seeding call, in the same way `exp3` does —
but neither records two code paths of one configuration, so no two tracked
manifests of this repository contradict each other because of it. The fixed-vs-fresh
comparison — this repository's one solid Rung 1 finding — is unaffected, and
was checked directly: the two arms draw **identical** per-seed initial weights
(`50b106e83b3bb8c7`, `26cec94b0ea967ef`, `19b718a593a9e645`), because both
arms consume the same number of permutations per epoch, so the batch regime
really is their only difference. The defect is in the *seed's meaning*, not in
any published figure. Fixing it properly (seeding before construction, then
re-running the affected rungs) is a separate measurement campaign with new
numbers, and it is not performed here: it would replace published manifests
rather than explain them.

**2026-11-16 — the code is fixed; the manifests are not yet re-measured.**
`exp1`, `exp3` and `exp4` now seed **before** constructing the model
(`build_seeded_model`, `build_autoencoder`, `_build_model`), and
`tests/test_seed_pins_init.py` holds the property with the audit's own
instrument: the digest of a seed's initial weights is the same alone, after
another seed, and at every level of the sparsity sweep. The consequence is
stated here rather than left to be discovered: the tracked manifests of those
three experiments were recorded **before** this change, so re-running their
commands today starts from different initial weights and will not reproduce
their per-seed values to the digit. They remain the record of what the pre-fix
code measured. The re-measurement that replaces them is open work, and no
published number has been changed in anticipation of it. `exp2`, `exp5` and the
capstone are unaffected: they already seeded before construction.

**2026-11-17 — the re-measurement.** The fix above was applied (`build_seeded_model`,
`build_autoencoder`, `_build_model`) and the affected experiments were re-run: Rung 3 on CPU,
Rung 1 and the content task on a free Kaggle GPU from the immutable tag `v2.0.0-rc1`, and the
Rung 4 and Rung 5 cascades on CPU against the new checkpoints. Every pre-fix manifest is kept,
unedited, as `results/<name>_pre_seedfix.json`. What the re-measurement showed:

- **Rung 3: the contradiction closed.** The single-sparsity manifest and the sweep's 0.010 row
  now agree (20.00 ± 0.00 both), which is the 2026-11-12 diagnosis confirmed. The phase transition did not
  move; the extreme-sparsity tail moved within its spread (16.33 ± 0.94 at 0.001).
  The pentagon geometry check (5 features into 2 dimensions) has no manifest and was **not** re-run in this pass
  (it takes hours on the CPU used here): its figure and its gap statistics predate the fix and are reported as such. *(Later: re-run with a manifest on 2026-12-12; see the sixteenth audit.)*
- **Rung 1 and the fixed-vs-fresh comparison: the findings held.** Heads form early, in the first layer,
  and copy by position; fixed batches still memorize (0.0046 ± 0.0003
  against 0.5352 ± 0.0001).
- **Rung 4: two numbers moved by more than their own error bar.** Head ablation 0.5895 ± 0.1405 (was
  0.4445 ± 0.0425) and path patching 0.7052 ± 0.0411 (was 0.8215 ± 0.1255).
- **Rung 5: the dictionary is less dead than reported.** 65.6% of features never fire (was 78.1%).
- **The content task changed verdict.** PARTIAL became NEGATIVE: no head is confirmed on any seed.
  The behaviour is unchanged (content-based on 3/3 seeds); the *circuit* is a single head on one
  seed and a distributed group on the other two, so the earlier "carried by a single head on 3/3
  seeds" described one initialization.

No threshold, budget or decision rule was changed after seeing a number, and no seed was dropped. The
documents that quote these numbers were updated in the same change, and `make docs-audit` checks the tables.

## 2026-11-11 — The published verdict was not the verdict the code computes, and the run's strongest numbers were never published

The eleventh audit, and the first one that audits the repository's own
*conclusion* rather than its instrument: it found that the headline result of
issue #200 — the content-based induction task — was published with a verdict
that the committed code could not reproduce, and that the run's strongest
measurements were missing from the record entirely.

**What was broken.** Four things, each independent of the others:

1. **The verdict could not be computed at all.** The training run was pinned
   at commit `88147ee`; the cascade that measures criterion 7 was executed
   afterwards, at `891ef46`. The verdict module refused the whole run for
   that difference ("a cascade from a different commit is not the
   pre-registered instrument"), so `make content-verdict` exited 1 with
   `RUN STATUS: INCOMPLETE` and **no verdict**, while
   `portfolio/RESULTS.md` published a PARTIAL verdict and told the reader the
   artifact was "regenerated with `make content-verdict`". The published
   number was not derivable from the committed evidence.

2. **The published per-seed table did not match the manifests.** The table
   said "Path patching: NOT MEASURED" on every seed. The exp4 addendum
   manifest records `path_patch_measured = 1` and
   `mean_path_patch_effect = 1.0771` on seed 0 — the criterion is *measured*
   and it *passes*. With the cascade joined, seed 0 is POSITIVE (7/7), not
   PARTIAL.

3. **The strongest numbers of the run were never published.** The mechanism
   report — the *secondary* report the pre-registration asks for — was
   computed, written into the manifest and then left out of the record. It
   says that on the two seeds the per-head rule calls NEGATIVE, the model
   copies at **0.9976 / 0.9988** (non-modal 0.9972 / 0.9986) against a
   fixed-offset baseline of **0.155 / 0.158**, and that **one head alone
   removes 0.9298 / 0.9402 of the copy accuracy**. The published table's
   "NOT MEASURED" cells made that look like an absence of evidence where the
   evidence was in the manifest all along.

4. **The paper described a sweep that has never run.** `main.tex` carried a
   "Deviations from Pre-Registration" paragraph about the phase-diagram
   cells ("no cell is DENSE", a SPARSE count of "4 / 2 / 6", a
   `NOT_GROKKED` gate). No `results/phase_diagram_*.json` manifest exists
   anywhere in the repository or in the downloaded GPU outputs, and
   `configs/phase_diagram_ablation.yaml` claimed the reduction decision was
   taken "after the sweep ran on GPU". The sweep has not run. This is the
   "documentation ahead of its evidence" failure the ledger exists to
   prevent, in the one document a reader is most likely to take at face
   value.

**What it changes.** The verdict is now **two verdicts, published side by
side**: the pre-registered one (the training run alone — criterion 7 was not
part of it, so it is `NOT MEASURED` there — seed 0 PARTIAL, seeds 1–2
NEGATIVE, run PARTIAL) and the causal addendum (the same run plus the
cascade, with the commit difference declared in its provenance — seed 0
POSITIVE, seeds 1–2 NEGATIVE, run NEGATIVE by the frozen majority rule). The
strict refusal still exists for the merged mode. The mechanism report is
published with its numbers. The paper's paragraph about the sweep is deleted
until the sweep has run.

**What it does not change.** The seven criteria, their thresholds and the
decision rule are untouched. No number is re-tuned after seeing the data, no
seed is dropped, and the budget is not extended. The word "induction head" is
still not used for this task. The retraction of the two "NEGATIVE" seeds as a
statement about the *model* is **not** a retraction of the verdict: the
verdict stands as the frozen rule applied to the frozen instrument, and what
changes is that the record now also carries the measurements that explain
what the verdict is about.

## 2026-11-04 — Finalization of Content Task Instrumentation
The standard-geometry CPU de-risk (`results/induction_content_derisk_standard.json`) was successfully run, and the verdict module (`src/experiments/content_verdict.py`) computed the verdict. The run is `INCOMPLETE` (due to being a de-risk pilot with seed 0 only), but the instrumentation and verdict criteria are verified. The full GPU run is queued and pending. *(Later: it ran on 2026-11-09 and again on 2026-11-17; see Rung 1b in [RESULTS](RESULTS.md).)*

The tenth audit, again before the GPU run. The 2026-10-25 de-risk made the
central shape visible: the model copies by **content** (0.9993 overall,
0.9991 on non-modal queries, 0.8347 above the fixed-offset baseline) while
`total_induction_heads = 0`, because K-composition is 0.0918. Three
candidate heads carry the copy jointly: group ablation 0.9956 against a
largest single-head drop of 0.0986. The instrument as shipped would have
described that model as "NEGATIVE (unexplained)" without naming the circuit
it had measured, and could have computed its causal criteria from a model
it never trained.

**What was broken.** Four things, each independent of the others:

1. **Criteria 1–2 read the screen's peak, not the confirmed head's mass.**
   The pre-registration says "`content_mass` of the **confirmed** head";
   the code read `peak_content_mass`, the best head on the screen,
   confirmed or not. A strong head the detector rejected could carry both
   criteria for a weak confirmed one. `exp1` now records
   `confirmed_content_mass` (the strongest confirmed head; the key is
   omitted when none is confirmed) and the criteria read it. No threshold
   moved.

2. **A missing head was a verdict, not a missing measurement.** Criteria
   1–2 are head-dependent, so with no confirmed head there is nothing to
   measure. They are now `NOT MEASURED`, like criteria 6–7; the run can
   still fail the behavioural criteria 3–5, but it cannot fail a causal
   criterion it never measured. `exp1` no longer writes a fabricated
   `confirmed_content_mass`.

3. **The cascade could analyse a different model.** exp1's rolling
   checkpoint carried only weights, optimizer state and epoch: not the
   model seed, not the task, not the commit. exp4 could load
   `checkpoint_seed1.pt` for seed 0, a stale epoch, or weights trained by
   another commit, and exp5 could train its SAE on a different model's
   activations. Checkpoints now record `git_sha`, `git_dirty`, `seed` and
   `task`; exp4 checks the architecture, seed, task, final epoch and
   commit (`--source-epochs`, `--source-git-sha`) and exp5 takes
   `--source-model-seed`; both manifests record the loaded checkpoint in
   `source_provenance`, and the verdict refuses a cascade that fails any
   check.

4. **A dead session lost the seeds it had finished, and the verdict was
   never saved.** The multi-seed manifest was written only after the last
   seed; a disconnect at seed 2 discarded seeds 0 and 1. Each seed now
   writes a complete per-seed recovery manifest, `merge_manifests.py`
   rebuilds the aggregate (refusing mixed configs, commits, environments
   or seed sets), the GPU session saves `results/content_verdict.json`
   next to the manifests, and `pin_remote_run.py --only` names the records
   so the recovery files and the verdict are not installed as evidence.

**What it changes, measured before the GPU run.** The seven criteria and
their thresholds are untouched. The mechanism report now names a
distributed content circuit when it measured one — group ablation, content
mass, single-head drop, and exp4's group path-patch effect — and labels it
a **secondary finding**. A NEGATIVE stays NEGATIVE; the report explains
the mechanism the per-head rule did not confirm. The pre-registration's
2026-11-01 addendum records all of this, and the standard-geometry
de-risk's shape is written there **before** the GPU run.

<!-- manifest: results/induction_content_derisk_standard.json -->

**What it does not change.** No criterion, threshold or decision rule. No
number is re-tuned after seeing the de-risk data, and the headline is not
rewritten from "a head" to "a circuit": the repository reports that no
single head passed the frozen per-head criteria and that the behaviour was
carried by a group.

## 2026-10-25 — The content-task instrument cannot measure its own question: wrong chance level, invalid shares, an empty candidate group, and a missing standard-geometry de-risk

The ninth audit, and the one that reaches furthest forward again: it is about
the experiment that is supposed to **close** Rung 1's open question, and it
found that the instrument as shipped would have produced a vacuous mechanism
report on the very case it exists to measure — a distributed copy.

**What was broken.** Six things, each independent of the others:

1. **The chance level used the wrong position.** `chance_content_mass`
   divided by `key + 1` instead of `q + 1`: the uniform mass at query `q` is
   spread over the `q + 1` positions the causal mask allows, not over
   `key + 1`. The old formula overstated the bar, so on the quick geometry
   the candidate screen selected zero heads (`n_candidate_heads = 0`), and
   the group ablation was a no-op. The addendum's reading
   "the candidates are not the carriers" is retracted — there were no
   candidates. Fixed in `src/experiments/copy_circuit.py`; the old manifest
   (`results/history/induction_content_derisk.json`) is kept as evidence of the bug.

2. **Attribution shares could exceed 1.** `dla_positive_share` and
   `dla_top_head_share` divided by the signed total, so they could exceed
   1 (observed 1.0698 on the de-risk manifest). They now divide by
   `sum(|v|)` and stay in `[0, 1]`.

3. **No aggregate measurement before the fix.** The de-risk had no
   `content_mass_excess`, `content_mass_ratio`, or group-concentration
   numbers — the sum over heads (0.695) looked meaningless without a chance
   baseline. Added to `mass_summary`.

4. **An empty candidate group is not "no circuit."** `classify_mechanism`
   now returns `undetermined — no candidate passed the 3x chance screen`
   when `n_candidate_heads == 0`, instead of falling through to "none".

5. **Fabricated zeros for unmeasured causal effects.** `exp4_circuit_patching`
   wrote `0.0` for `mean_path_patch_effect` when no head was confirmed — a
   causal measurement that was never taken. `exp1_induction_heads` did the
   same for `mean_copy_ablation_drop` when the confirmed set was empty, which
   made criterion 6 fail by fabrication. Both keys are now omitted and the
   verdict reports `NOT MEASURED`.

6. **The standard-geometry CPU de-risk was missing.** `results/induction_content_derisk_standard.json`
   did not exist; the prior 600-epoch attempt was killed at epoch 30. The run
   was re-added as `make reproduce-induction-content-derisk-standard` and has
   now completed (0.706 h, clean tree): the corrected screen selects **3
   candidate heads**, the group ablation removes **0.9956** of the copy
   accuracy, the largest single-head drop is **0.0986** (distributed), the
   dissociation probe says content (0.9129 vs 0.1793), and the DLA positive
   share is 1.0. The per-head *confirmed* count is 0 because K-composition is
   0.0918, below 0.40 — the model's circuit is distributed, not the single-head
   K-composition pattern the per-head rule looks for. That is recorded before
   the GPU run, not after it.

**What it changes, measured before the GPU run.** The instrument now has a
correct chance level, valid shares, an explicit empty-group semantics, an
exploratory mass-covering group (top 80% of content mass), and no fabricated
zeros. The pre-registration's addendum (c), dated 2026-10-25, records all of
this with both new manifests. At the GPU geometry the corrected instrument
finds the distributed circuit it was built for: three candidate heads, group
ablation 0.9956, largest single-head drop 0.0986, DLA positive share 1.0. The
seven criteria and their thresholds are untouched, and the mechanism report
remains **secondary**.

<!-- manifest: results/history/induction_content_derisk_fixed.json -->
<!-- manifest: results/induction_content_derisk_standard.json -->

**What it does not change.** The seven criteria, their thresholds and the
decision rule are untouched. No number is re-tuned after seeing the de-risk
data.

## 2026-10-22 — The content-task run could not have produced a verdict: a `KeyError`, a gate with no manifest, and a probe that contradicted the addendum

The eighth audit, and the one that reaches furthest forward: it is about the
experiment that is supposed to **close** Rung 1's open question, and it found
that the experiment as written would have spent a GPU session and then died
before it could say anything.

**What was broken.** Six things, each of them independent of the others:

1. **The verdict cell could not compute the verdict.** The seven criteria lived
   in a notebook cell, and criterion 7 (`mean_path_patch_effect`) was read out
   of the **exp1** manifest — a metric only the **exp4** manifest carries. The
   cell raised `KeyError` on the first seed. The cell that printed the cascade's
   numbers had the same bug: it read `mean_ablation_effect`,
   `mean_path_patch_effect`, `mean_activation_recovery` and `checkpoint_epoch`
   out of the exp1 manifest. Step 2b was the last cell before the download, so
   the session's artifacts would have been lost with the crash.
2. **The CPU gate had no evidence.** The gate's third item — "the end-to-end run
   completes and writes a manifest with the new fields" — was not backed: both
   de-risk runs were launched without `--save-manifest` (`'save_manifest': False,
   'manifest_path': None` in both logs), no `results/*content*.json` exists, and
   the two logs are gitignored. The numbers the addendum quotes (0.5288, 0.4521,
   0.146, 0.183) were not traceable from a clone — the 2026-10-11 failure mode
   again, on the note that was written to prevent it.
3. **The addendum omitted the measurement that contradicted it.** The same
   de-risk run printed `content mass 0.122 vs positional mass 0.253 ->
   POSITIONAL copy`. The addendum reported the *behaviour* (copy accuracy 0.53
   against a 0.21 fixed-offset ceiling) and did not report the probe. Both are
   true and they are not the same kind of statement — the behaviour is the
   model's answer, the probe is a per-head attention maximum — but the omission
   hid the exact tension the run has to resolve.
4. **The per-head screen cannot see a distributed circuit.** The de-risk's best
   head held 0.146 of the content mass against a 0.30 screen, with 0/8 heads
   confirmed, *while the model copied by content*. A copy spread over k heads
   puts ~1/k of the mass in each head: every one of them falls below the screen
   while the sum does not. There was no aggregate measurement, no group
   ablation and no attribution in the repository — the addendum itself said the
   distribution over the heads was "the first thing to measure", and nothing
   measured it.
5. **The emergence run could have cost twice the budget.** `--stop-rule
   mechanism` waits for a head *above* the first layer, and the periodic task's
   whole circuit was in layer 0 — so the rule had a good chance of never
   firing, silently turning the emergence run into a second full-budget run.
6. **The vocabulary answered a constraint this task does not have.** The
   periodic task needs 2048 because its prefix is sampled *with replacement*;
   the content task's key is sampled *without* replacement, and 44 distinct
   tokens suffice. The standard-geometry CPU probe was still at the *uniform*
   prediction after 400 epochs at 2048 (train loss 7.6246 against
   ln(2048) = 7.6246), while the quick geometry at **vocab 256** had reached a
   copy accuracy of 0.53.

**What it invalidates.** Nothing that has been published — the content task
has not run yet. What it invalidates is the *plan*: the pre-registration's
addendum of 2026-10-22 (a) claimed a manifest that does not exist, (b) omitted
the probe's contrary verdict, and (c) left the GPU run with a verdict code that
could not execute and a stop rule that could not fire.

**What it changed, measured before the GPU run.** The instrument is now
testable, and the protocol is amended in the pre-registration's second
addendum — *before* the run, with the seven criteria untouched:

- `src/experiments/content_verdict.py` holds the seven frozen criteria, joins
  the exp1 and exp4 manifests per seed, and never guesses: a criterion whose
  measurement is missing is reported missing, and a run whose manifest does not
  carry the measurement gets the status `INCOMPLETE` and **no verdict** — "the
  model has no content-based induction head" and "this manifest never measured
  one" are different statements.
- `src/experiments/copy_circuit.py` adds the circuit-level measurement: the
  aggregate content mass and its concentration, the **group ablation** next to
  the single-head ablations, and the first-order **logit attribution** of every
  head to the content-vs-position contrast. The candidate group is fixed by a
  rule that reads the data and the attention masses and never the outcome.
- The cascade's counterfactual is a **minimal pair** (one token changed, in the
  same sequence) instead of a different sequence, and the cascade now runs when
  the *behaviour* is content-based — not only when a per-head detector fires.
- The content task's standard config is a pinned preset (`--content-standard`)
  with the vocabulary amended to 256. The 2026-10-25 addendum removed the
  separate emergence run: the full run records `confirmed_epoch`, so the
  early-stopped run added no measurement the verdict uses.
- The notebook's artifacts are zipped **before** the verdict, and the verdict
  cell is the last one: a verdict that crashes must not cost the session.

**What it does not change.** The seven criteria, their thresholds and the
decision rule are untouched, and the mechanism report is explicitly
**secondary**: it describes the circuit, it does not decide the verdict. The
periodic task's numbers, the Rung 2/3/5 results and the 2026-10-19 audit's
verdicts are untouched — this audit is about the instrument of the *next* run.

## 2026-10-19 — The induction detector measured the *previous-token* head: every "0 / N heads" was a statement about the detector

The seventh audit, and the one that reaches furthest back: it invalidates the
head counts this repository has published since 2026-08-02 — not by finding them
wrong, but by finding that **the thing that measured them measured a different
circuit**.

**What was broken.** Two detectors, both wrong, in different ways:

- `exp1_induction_heads.analyze_induction_heads` and
  `compute_attention_entropy` measured the attention mass on the offset
  `q → q-1` — the **previous token** — and called it "diag+1". On this task's
  `prefix + prefix` layout the induction (copy) offset is `q → q-L+1`, where
  `L` is the prefix length: at a second-copy query `q`, the token `x[q]` has
  its previous occurrence at `q-L`, and the token to copy sits one position
  later. A head that attends to `q-1` is a different circuit, and it does not
  copy the repeated token at all.
- `exp4_circuit_patching.detect_induction_heads` measured
  `attn_probs.diagonal(offset=1)` — the strict upper triangle of a *causal*
  softmax, which is identically zero. That detector could never fire, on any
  model, at any scale.

**Why it survived a year of audits.** The planted tests planted the same wrong
pattern: `_planted_patterns` put the mass on `q-1` and asserted it was
detected. A test that encodes the bug passes the bug — and the "0 / 8 heads"
headline it protected was, all along, the detector's verdict.

**What it invalidates.** Every head count this repository has published —
"0 / 8" at Rung 1 (2 layers × 4 heads), "0 / 4" at Rung 4 (2 layers × 2
heads, three seeds) — is retracted as *uninterpretable*: it is a statement
about the detector, not about the model. The numbers are not "wrong" in the
direction they point (no head was confirmed, and the planted tests still show
the previous-token head is not an induction head); they are simply not
measurements of induction.

**What it changed, measured the next day.** The corrected detector on the
standard-scale GPU run (2026-10-20) finds **2–3 heads per seed** with a
copy-offset mass of **0.95** — so the retracted "0 / 8" really was a detector
artifact, and the model *does* form a copy head within 50 epochs. The causal
interventions land too: ablating the confirmed head costs **0.44** of the
logit difference and path patching attributes **0.82** of its direct effect
on the logits to that head. What the probe adds is the *mechanism*: the copy
follows the fixed offset, not the previous occurrence of the same token, and
the K-composition between layers is 0.05 — so this is a single-head
**prefix-copying** circuit, not the two-step induction circuit. The full
numbers are in the Rung 1 and Rung 4 sections; the decision is ADR-0032.

**What replaced it.** One detector, shared by Rungs 1, 4 and 5
(`src/experiments/induction_detection.py`):

- the **induction mass** on the copy offset `q-(L-1)`, averaged over the
  *collision-free* queries only (those whose nearest previous occurrence is
  exactly `q-L`), so the ambiguous positions in a prefix that contains a
  repeated token neither dilute nor inflate it;
- the **previous-token mass** on `q-1`, kept as an explicitly labelled
  control — the number the old detector called "diag+1";
- the **duplicate mass** on `q-L` (Nanda's Step 1) and the **content mass**
  on `prev(q)+1`;
- **confirmation** requires the mechanism, not just the mass: a head counts
  only when its layer is composed with an earlier layer at a K-composition
  score ≥ 0.4 (the first layer has no earlier layer and is confirmed on the
  mass alone, and the report says so).

The planted tests were rebuilt around the *task layout*: the copy offset must
fire; the previous-token offset, the duplicate offset, an off-by-one, uniform
attention and self-attention must not. The same constructions are repeated at
the weights level, on a real model.

**The caveat that the fix exposes.** On `prefix + prefix` the previous
occurrence of the current token is *always* at `q-L`, so a circuit that
copies by content and a circuit that copies by a fixed offset are the same
function on this task — no in-distribution measurement can separate them, and
the K-composition score cannot either (it reads the previous occurrence from
a layer-0 head's argmax, which on a periodic task is the same position). The
new **dissociation probe** does separate them: it feeds a batch whose second
half is a *permuted* copy of the prefix, where the content target and the
fixed offset point at different keys. Until that probe has run on a given
checkpoint, the honest wording for a detected head is *"prefix-copying head
at offset L-1"*, not *"induction head"*.

**What it does not change.** Rung 2 (grokking), Rung 3 (superposition) and
Rung 5's synthetic SAE baseline are untouched — none of them depends on the
induction detector. The fixed-vs-fresh-batches comparison (53.5% vs 0.45%)
survives: it is an accuracy measurement, not a head count. What is retracted
is only the *head-count annotation* on both arms.

**The cascade, finally one model.** Rung 4 used to train its *own*
decoder-only model while claiming to match exp1's attention-only config, with
a batch size of 64 against exp1's 128 — so the two "matched" runs took 384k
and 192k optimizer steps respectively over the same data, and the parity test
only compared the flags both presets happened to set. `exp4 --from-checkpoint`
now loads exp1's checkpoint and analyses *that* model; the parity test covers
the batch size and the step count, and the interventions (activation
patching, head ablation, path patching) run unchanged on either model family.

## 2026-10-14 — The NO-GROK verdict was the metric's fault: the sparse circuit was there all along

The 2026-10-08 audit predicted exactly this: an L1-mass `k_99` calls a clean
sparse embedding dense because noise spreads over every bin. The re-run it asked
for (`notebooks/kaggle_grokking_p113.ipynb`, run on a free Kaggle GPU 2026-10-14)
confirms the prediction on real embeddings:

| Run | Protocol | val accuracy | k_energy_90 (of 56) | energy_sparse | L1 k_99 (the old reader) |
|-----|----------|--------------|---------------------|---------------|--------------------------|
| Job A | Nanda-faithful, 40k full-batch steps × 3 seeds | 0.9999 ± 0.0002 | **5.7 ± 1.2** | **3/3 seeds sparse** | 109–110 / 113 |
| Job B | the historical repo protocol, re-run × 3 seeds | 1.0000 ± 0.0000 | **8.7 ± 1.2** | **3/3 seeds sparse** | 110 / 113 |

The model solved modular addition **with** the sparse Fourier circuit in both
protocols; the 2026-08-11 NO-GROK verdict read the same embeddings through the
falsified classifier. The training, the split fix, the checkpoint machinery and
the multi-seed manifests were all correct — only the reading was wrong.

**What this changes**: the primary flagship is REPRODUCED, not a negative. ADR-0003
row 1's NO-GROK stamp is retracted; the Phase 7 capstone gate flips from the
honest-negative answer to the positive one (as that note's own supersession
clause required); issue #167 closes; the protocol-ablation phase diagram (#168)
unblocks from the Nanda-faithful setup. The P=59 positive control (2026-09-27)
carried the same metric defect and was re-measured on 2026-10-19 (issue #196):
**2 of 3 seeds sparse** — a MIXED verdict, not the "sparse" label the first
reading carried. See Rung 2 below for the per-seed numbers.

**What this does not change**: the frequency ablation (keep 59/59 → 0.0000) and
the generalization-epoch progress measures remain valid evidence; the figures
generated from the seed-0 CPU checkpoint remain valid visualizations, and were
regenerated 2026-10-17 from the P=113 seed-0 GPU checkpoint of job A with their
captions corrected to the sparse (energy) reading (`portfolio/figures/exp2_grokking_curve.png`,
`portfolio/figures/exp2_fourier_weights.png`, `portfolio/figures/exp2_frequency_ablation.png`,
`portfolio/figures/exp2_progress_measures.png`;
re-analysis provenance `results/history/grokking_p113_gpu_reanalysis.json`).

## 2026-10-11 — Integrity pass: the one solid finding had no manifest behind it

The repo's own headline called the fixed-vs-fresh-batches comparison "the one solid
finding" and quoted **0.05% vs 52.2%** validation accuracy. That number appeared in nine
documents — README, this ledger, the LaTeX paper, the premiere ledger, three premiere
channels, and the induction-heads note — and **no manifest in `results/` contained it**.
`make verify-claims` reported 0 problems, because the checker only verifies numbers that
carry a manifest tag, and this one never had one.

Re-run for real, 3 seeds per arm, identical config, batch regime the only difference
(`make reproduce-induction-batches`):

<!-- manifest: results/exp1_induction_fixed_batches.json -->
<!-- manifest: results/exp1_induction_fresh_batches.json -->

| | Fixed | Fresh |
|---|---|---|
| Was claimed (prose only — no tracked manifest, and never had one) | 0.05% | 52.2% |
| Actually measured | **0.45% ± 0.03%** | **53.53% ± 0.03%** |

Same conclusion — two orders of magnitude in the same direction — but different numbers,
and the claimed config (`vocab_size=2048, seq_len=24, d_model=32, num_train=1024`) was not
the config that produced them either. The corrected values, the real config, and the
manifest tags are now in Rung 1 above, in
`results/exp1_induction_{fixed,fresh}_batches.json`.

**This is the fifth audit and the first one that found a *good* claim was unbacked rather
than a bad claim being wrong.** The distinction matters: the previous four found numbers
that were wrong. This one found the repository's strongest number had no evidence at all,
which is a different failure — it would have survived any number of correctness checks,
because nothing was checking it.

**Also found the same day.** `verify_claims()` globbed `results/*.json` and checked every
file, including untracked scratch. Running `--quick` (a reduced smoke config, which is
necessarily recorded against a dirty tree) failed the whole checker for a file no document
cites. It now checks only git-tracked manifests; the contract for tracked files is
unchanged.

**Fixes**: both arms are now runnable and re-runnable
(`make reproduce-induction-batches`), every public number carries a manifest tag, and
`verify_claims()` gained three rules that would have caught this class of bug on day one —
see `src/results.py` and `tests/test_verify_claims_scope.py`.

## 2026-10-08 — Integrity pass: a paper section written ahead of its data

`verify-claims` reported 0 problems while `portfolio/paper/` contained a phase-diagram
section with claims that no manifest backed. Root cause: the checker only read RESULTS.md
and only tested that a tagged path *existed*. Found by reading the paper, not by running it:

- `grokking_phase_diagram_section.tex` asserted "sparse at P=11, 17, 29", a fitted boundary
  `C≈60` and a model-size sweep; the only manifest behind it
  (`portfolio/phase_diagram_manifest.json`) was a 100-epoch test run with
  `aggregate: {}` and validation accuracy ≈ 0.004.
- `main.tex` tagged `results/phase_diagram_*.pt` (gitignored, not even JSON) and included
  figures from `../../figures/` (gitignored), so the paper could not be built from a clone.
  Its `<!-- manifest -->` tags were HTML comments inside LaTeX (typeset as text), and one
  figure was closed with an HTML `</figure>`.

**Rung 2's Fourier metric (found the same day).** `analyze_fourier_sparsity` takes `k_99` as the
number of frequencies holding 99% of the *L1* mass. L1 mass is dominated by noise spread over every
bin, so a clean 5-frequency embedding with 1% additive noise is called dense
(`tests/test_grokking.py::TestFourierEnergySparsity` pins this); `k_99 = 111/113` therefore could
not tell a sparse circuit from a dense one. The protocol also differs from Nanda et al. in five ways
(minibatches, gradient clipping, per-step embedding renormalization, LayerNorm, default Adam betas),
and `run_single_seed` silently ignored `--no-normalize-embeddings` and `--schedule`. Small-modulus
cells were also untrained: the budget was counted in epochs, and at P=29 an epoch is 2 steps. The
P=113 checkpoints no longer exist, so the verdict is re-run, not re-analysed: `--protocol nanda`
plus the new `fourier_energy_sparsity`, jobs in `notebooks/kaggle_grokking_p113.ipynb` (GPU; ~0.6
s/step on the author's CPU). Until it lands, Rung 2 carries no dense/sparse claim.

**Fixes**: `verify_claims` now also checks the `.tex` sources; a manifest tag must resolve to
a git-tracked `.json` with a non-empty aggregate; every `\includegraphics` target must exist
and be tracked; LaTeX tags use `% manifest: …`. All falsified by tests that fail on the old
code (`tests/test_results.py::TestVerifyClaimsPaperAndManifestQuality`). The unsupported
section, its 3 figures and the test manifest were deleted rather than caveated, as with
Rung 6 ACDC on 2026-08-01.

## 2026-08-02 — Micro-Phase 8, the Evidence Pass: correct-but-unmeasured code gets measured

The 2026-08-01 Validity Pass fixed *what the code measures*. It left the repository
correct and almost entirely **unmeasured**: Rung 2 had never run, Rungs 1 and 4 had no
post-fix standard-scale numbers, Rung 3 had never reproduced, Rung 5 was real only on
synthetic data. This pass built a multi-seed provenance harness
(`src/experiments/runner.py`, `src/results.py`, `make verify-claims` —
[results-manifests-and-provenance](../vault/06_production_ai/notes/results-manifests-and-provenance.md)) and pointed it at every rung
that fits this machine's CPU budget. What it found:

- **Rung 3's root cause, finally found.** The 2026-07-26 and 2026-08-01 audits both
  observed flat, near-zero "feature recovery" and could not explain it (the 2026-08-01
  tied-weights fix was a real correctness fix that changed nothing measurable). The
  architecture had no actual bottleneck — the dataset pre-compressed features before the
  model ever saw them, so the model was expanding an already-solved problem, not
  compressing anything. Rewritten to the canonical Elhage et al. setup (real
  `n_dimensions < n_features` bottleneck, decoder bias, ground-truth-free metrics); the
  phase transition now reproduces cleanly and immediately: **10/20 → 20/20 features
  represented as sparsity drops from 0.5 to 0.01.** See
  [superposition-setup-validity](../vault/05_llm_engineering/proofs/superposition-setup-validity.md) for the full reconstruction
  with the diagnostic numbers that found it, and
  [ex-01-falsify-your-own-metric](../vault/06_production_ai/exercises/ex-01-falsify-your-own-metric.md) for why the *old* metric
  couldn't have told the difference between broken and working even if the architecture
  had been right.
- **Rung 1's task design was ill-posed for its entire history.** The repeated-token
  generator's prefix needs no repeated tokens (else "the previous occurrence of the current
  token" is ambiguous). The pre-existing `vocab_size=32`/prefix-length-32 default gave a
  **>99.99%** chance of a repeated token in the prefix — a birthday-problem calculation, not
  a guess (`prefix_duplicate_probability()`,
  [ex-03-induction-task-design](../vault/06_production_ai/exercises/ex-03-induction-task-design.md)). Fixed (`vocab_size=2048`
  standard / `256` quick, ~20-23% collision). Fixing it alone did **not** produce induction
  heads at quick scale (`diag1_mass` peaked at 0.125, still below the 0.3 threshold) — a
  second, independent question this pass also built the tooling to test.
- **The fixed-dataset memorization hypothesis: confirmed, and it's large.** A matched
  800-epoch comparison (identical config, only `--fresh-batches` toggled) found the fixed,
  reused-every-epoch dataset causes catastrophic overfitting — val accuracy decays to
  **0.45%** (below random chance) while val loss climbs to 24.3 — versus fresh, resampled
  batches stabilizing at **53.5%** val accuracy with no train/val gap at all. Neither
  condition crossed the induction-head detection threshold within this (still sub-standard)
  budget, but the fresh-batches trajectory was still improving at epoch 800 while the fixed
  condition was actively regressing. See
  [induction-heads](../vault/04_nlp_and_transformers/notes/induction-heads.md) for the full table.
- **SAE on real activations, for the first time.** `exp5_sae_dashboard.py --activations-from`
  now harvests genuine residual-stream activations from a trained induction-heads
  checkpoint via a forward hook on `ln_final`, instead of only ever training on
  `ActivationGenerator`'s synthetic baseline. Added the pre-encoder bias (`x - b_dec`,
  Bricken et al.'s actual architecture — the prior SAE had no `b_dec` at all). First real
  run: **99.97% FVE, L0 = 136/256 (53% of the dictionary active), 0% dead features** —
  reconstructs *better* than the synthetic baseline (97.2% FVE) but far less sparsely (53%
  active vs. 17.4%). Read honestly, not as an unqualified win: this is more consistent with
  a small, undertrained 32-dimensional residual stream being easy to reconstruct densely
  than with the SAE finding genuinely sparse, interpretable features — see Rung 5 below.
  **Smoke check (2026-10-03)**: `scripts/verify_sae_induction.py` on a local SAE saw max
  activation ~8.1 and L0 ~250/512 (~49% active). This is not evidence of induction features;
  it is consistent with the dense-reconstruction reading above. See
  [execution log](projects/capstone/index.md).
- **Also this pass**: fixed a CI/local dev mismatch where `python-version: '3.11'` was
  pinned in `.github/workflows/python-ci.yml` while `uv.lock` and `[tool.mypy]` both target
  3.12 — the same class of silent mismatch that hid mypy crashing on numpy's stubs for an
  unknown period before 2026-08-01. The non-blocking mypy step now distinguishes "reported
  errors" (exit 1, fine) from "mypy itself crashed" (exit 2, now fails the build) instead of
  swallowing both with `|| true`. Added a small, honestly-scoped blocking mypy allowlist
  (`src/results.py`, `src/experiments/runner.py` — the only two candidate modules that
  turned out to actually be clean; `src/reproducibility.py` and `src/models/` were checked
  and are not). `portfolio/paper/` LaTeX scaffold added (structure only — no prose; see its
  own `main.tex` for what's still a `% TODO`).
- **Not done this pass, tracked as the next blocker**: the P=113 grokking flagship still
  has not run — `exp2_grokking.py` now has `--seeds` and
  `notebooks/colab_grokking_full_run.ipynb` is hardened for a 3-seed Colab run, but the run
  itself needs a GPU this environment doesn't have. This is still the single most important
  open item in the repository.

## 2026-08-01 — Validity Pass: three causal claims were measuring the wrong thing

A code-level audit (not a re-run — a *reading* of what each intervention actually touches)
found that Rungs 1 and 4's causal claims rested on interventions that didn't do what their
names said:

| # | What was wrong | Where | What it actually did |
|---|---|---|---|
| 1 | Ablation zeroed a post-mixing tensor | `exp1_induction_heads.py`, `causal_ablation()` | Hooked `W_O`'s *output* — already mixed across every head — and zeroed an `n_heads`-way slice of it. That zeroes an arbitrary residual-stream subspace, not a head. |
| 2 | Patch never reached the residual stream | `exp4_circuit_patching.py`, `run_activation_patching()` | Hooked the MLP's *input* (a normalized copy of resid_mid). The residual skip two lines later re-reads the block's own unpatched `x` — the patch changed the MLP branch's output but nothing that survives to the next layer. |
| 3 | Metric measured confidence, not correctness | same function | `top1 − top2` on the model's own logits. A model confidently wrong scores identically to a model confidently right. |
| 4 | A plotted metric was on the wrong scale | `exp1_induction_heads.py`, `compute_attention_entropy()` | `diag1_mass` summed per-head signal across heads instead of taking the max — a `[0, n_heads]`-scale number plotted against a per-head `0.3` threshold. Root cause of the 2026-07-26 "mass ≈ 1.0 but 0 heads detected" discrepancy: never the same unit. |

**Fixes applied**, all with falsification tests that would have failed against the old code
(see [intervention-validity](../vault/05_llm_engineering/proofs/intervention-validity.md) for the full reconstruction):
- `causal_ablation()` now uses a `head_mask` applied *before* `W_O`, matching the approach
  `exp4_circuit_patching.py` already had right for its own head ablation. Falsified with:
  ablating every head in every block must reproduce the model's no-attention baseline
  *exactly* — `tests/test_induction_heads.py::test_ablating_all_heads_collapses_to_no_attention_baseline`.
- `run_activation_patching()` now hooks the block's `attn` module directly (its output is
  already post-`W_O`, the exact tensor added to `resid_pre`), and defines
  `logit_diff = logits[answer] − logits[counterfactual]` against real task labels instead
  of `top1 − top2`. Falsified with: patching a run against *itself* must be an exact no-op
  — `tests/test_exp4_circuit_patching.py::TestActivationPatching::test_self_patching_is_a_no_op`.
- **Path patching was added** (`run_path_patching_to_logits()`) — it had a note
  (`04_nlp_and_transformers/notes/path-patching.md`) and a commit scope but no
  implementation anywhere in `src/` before this pass. It isolates a single head's *direct*
  effect on the logits by decomposing `attn_out` through `W_O`'s per-head column blocks,
  distinct from activation patching's inclusion of effects mediated through later layers.
- `diag1_mass` now takes the max over heads (and over layers), making it comparable to the
  0.3 per-head threshold it's plotted against.

**Also this pass:**
- **Rung 6 deleted, not fixed.** `exp6_automated_circuit.py` plotted `rng.poisson`/`rng.beta`/`rng.exponential`
  draws labeled "Faithfulness" and "Time to Discovery." Labeled a placeholder in logs, but
  fabricated numbers next to real results in a portfolio repo are a liability even when
  labeled. Revisit only with a real ACDC implementation.
- **RoPE convention fixed.** `cos`/`sin` were built with `repeat_interleave(2)` (interleaved-pairs
  convention) but rotated with a `chunk(2)`-based `_rotate_half` (half-split convention) — two
  incompatible layouts. Every position still got a distinct signal (so training didn't
  obviously break), but the relative-position property RoPE exists for — that the attention
  score between positions *i* and *j* depends only on *i − j* — did not hold. Fixed and now
  covered by `tests/test_decoder_only_transformer.py::test_relative_position_invariance`.
- **Superposition (Rung 3) weights are now tied** (`decoder.weight == encoder.weight.T`,
  the canonical Elhage et al. setup) instead of two independently-learned matrices. This
  was a real correctness fix — but a single-point empirical check (sparsity=0.01, quick
  mode) shows it **did not change** the flat/near-zero recovery the 2026-07-26 audit found
  (0.100 before, 0.100 after). My hypothesis that untied weights explained the
  discrepancy is **not supported**. The real root cause of Rung 3's non-reproduction is
  still open.
- **SAE dead-feature threshold fixed.** Was `1/(10·n_features)` — a threshold that got
  *looser* as the dictionary grew (backwards). Now a fixed `1e-4`, independent of
  dictionary size; `never_fires` (a stricter, unambiguous "dead") is also reported.
- **Unused MI tooling dependencies dropped**: `transformer-lens`, `sae-lens`, `circuitsvis`,
  `einops`, `seaborn`, `datasets`, `accelerate` were all pinned in `pyproject.toml` and
  never imported anywhere in `src/`. Removing them dropped ~100 transitive packages from
  `uv.lock`. The one prior reference (`transformer_lens.utils.reset_hooks()` in
  `src/reproducibility.py`) wasn't a real TransformerLens function and silently no-op'd.
- **`mypy`'s `python_version` was mismatched with the actual resolved interpreter**
  (config said 3.11, `uv.lock` resolves 3.12), which made mypy crash on numpy's stub files
  *before checking a single line of `src/`*. CI's `mypy ... || true` silently swallowed
  this, so the "54 pre-existing errors" comment that lived in `python-ci.yml` was never
  actually observed — mypy hadn't gotten far enough to produce it. Fixed the version
  mismatch; real strict-mode count is 154 errors (mostly missing generic type args, not
  caught bugs), left as tracked follow-up rather than rushed through in this pass.
- **Import-time filesystem side effect removed.** `import src` used to create a `figures/`
  directory as a side effect (each experiment module ran `FIGURES_DIR.mkdir()` at module
  scope). Moved into each `main()`.

## 2026-07-26 — Reproducibility Audit: Real Bug Found, Claims Reconciled to Evidence

`figures/` did not exist prior to this audit despite being referenced throughout this
document and `00_meta/00_home.md`. This session installed the minimal runtime deps
(torch-cpu, numpy, matplotlib, tqdm) and ran every rung's `--quick` mode on CPU to generate
real figures and cross-check the numbers already documented. Findings:

- **Grokking (Rung 2): found and fixed a real bug**, not just a compute bottleneck.
  `make_modular_addition_data` split train/val by **target class** (`(a+b) % P`) instead
  of by **equation** `(a, b)`. This left some output classes with zero training signal —
  the model was asked to predict classes its unembedding row never saw, which is not
  generalization, it's an unsolvable task. Produced exactly 0% validation accuracy even at
  trivial P=11 with no compute constraint, independent of the CPU/GPU bottleneck
  previously blamed. Fixed to hold out random `(a, b)` pairs, matching the canonical
  Power et al. / Nanda et al. setup where every target class appears in both splits.
- **Induction heads (Rungs 1 & 4): quick-mode detected 0 heads** despite diagonal+1
  attention mass reported near 1.0 — root-caused in the 2026-08-01 pass above (a metric
  scale bug, not a detection failure or a real absence of heads at standard scale).
- **Superposition (Rung 3): no phase transition observed** in a reduced sweep — flagged,
  partially investigated 2026-08-01 (see above), still open.
- **SAE (Rung 5): reproduced exactly** (97.2% FVE) on synthetic data.
- **ACDC (Rung 6): confirmed simulated/placeholder**, exactly as labeled — deleted 2026-08-01.

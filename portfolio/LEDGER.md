---
tags: [portfolio, results]
---

# Honesty Ledger

What went wrong in this repository and how it was corrected. The first two tables are the summary; the full entries, newest
first, are in [Ledger entries](LEDGER-ENTRIES.md). The results themselves are in [RESULTS](RESULTS.md).

<!-- manifest: results/grokking_nanda_p113.json -->
<!-- manifest: results/grokking_repo_p113_energy.json -->
<!-- manifest: results/grokking_p59_repo_energy.json -->
<!-- manifest: results/induction_content.json -->
<!-- manifest: results/exp4_content.json -->
<!-- manifest: results/exp1_induction_fixed_batches.json -->
<!-- manifest: results/exp1_induction_fresh_batches.json -->

## The mistakes, by kind

Almost every entry is one of six mistakes. The date is the entry where it was found.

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
| 2026-12-27 | A retraction removes the mistake | Two withdrawn instruments were still the solutions of two exercises |
| 2026-12-29 | The seed picks the circuit | The initial weights bias it, and weight decay decides which circuits are there to pick |
| 2026-12-31 | Weight decay makes circuits move | Removed after a circuit has formed, drift is as common as before |

Most rows are the same event: a claim passed its checks because no check looked at the thing claimed.

## Index of audits

| Date | Audit |
|------|-------|
| 2026-12-31 | [ADR-0058 run record: on a circuit that has formed, drift is as common without weight decay as with it](LEDGER-ENTRIES.md#2026-12-31--adr-0058-run-record-on-a-circuit-that-has-formed-drift-is-as-common-without-weight-decay-as-with-it) |
| 2026-12-29 | [ADR-0057 run record: without weight decay the circuits stop moving, and most of the second family never forms](LEDGER-ENTRIES.md#2026-12-29--adr-0057-run-record-without-weight-decay-the-circuits-stop-moving-and-most-of-the-second-family-never-forms) |
| 2026-12-28 | [ADR-0056 run record: the initial weights bias which circuit copies, and no training stream does on its own](LEDGER-ENTRIES.md#2026-12-28--adr-0056-run-record-the-initial-weights-bias-which-circuit-copies-and-no-training-stream-does-on-its-own) |
| 2026-12-27 | [The exercises still taught two withdrawn instruments, and the record index named documents that did not cite it](LEDGER-ENTRIES.md#2026-12-27--the-exercises-still-taught-two-withdrawn-instruments-and-the-record-index-named-documents-that-did-not-cite-it) |
| 2026-12-24 | [ADR-0053 run record: a few frequencies carry most of the capstone's addition, and the rule fails by a few points](LEDGER-ENTRIES.md#2026-12-24--adr-0053-run-record-a-few-frequencies-carry-most-of-the-capstones-addition-and-the-rule-fails-by-a-few-points) |
| 2026-12-24 | [ADR-0052 run record: no single circuit copies, and a third of the models change circuit while they train](LEDGER-ENTRIES.md#2026-12-24--adr-0052-run-record-no-single-circuit-copies-and-a-third-of-the-models-change-circuit-while-they-train) |
| 2026-12-24 | [ADR-0055 run record: the dictionary features follow the token about to be copied](LEDGER-ENTRIES.md#2026-12-24--adr-0055-run-record-the-dictionary-features-follow-the-token-about-to-be-copied) |
| 2026-12-24 | [ADR-0054 run record: later attention heads hide the name movers' effect, not the LayerNorm or the MLPs](LEDGER-ENTRIES.md#2026-12-24--adr-0054-run-record-later-attention-heads-hide-the-name-movers-effect-not-the-layernorm-or-the-mlps) |
| 2026-12-23 | [ADR-0049 run record: most dictionary features track neither the token nor the position, and two runs were not seeded](LEDGER-ENTRIES.md#2026-12-23--adr-0049-run-record-most-dictionary-features-track-neither-the-token-nor-the-position-and-two-runs-were-not-seeded) |
| 2026-12-23 | [ADR-0050 run record: with enough weight decay the capstone learns both tasks](LEDGER-ENTRIES.md#2026-12-23--adr-0050-run-record-with-enough-weight-decay-the-capstone-learns-both-tasks) |
| 2026-12-23 | [ADR-0051 run record: the content copy uses a circuit the account did not contain](LEDGER-ENTRIES.md#2026-12-23--adr-0051-run-record-the-content-copy-uses-a-circuit-the-account-did-not-contain) |
| 2026-12-23 | [The paper contradicted its own figure, and other sentences the checks could not read](LEDGER-ENTRIES.md#2026-12-23--the-paper-contradicted-its-own-figure-and-other-sentences-the-checks-could-not-read) |
| 2026-12-22 | [ADR-0048 run record: with the sign fixed, the name movers' direct effect is compensated downstream, on seeds not used before](LEDGER-ENTRIES.md#2026-12-22--adr-0048-run-record-with-the-sign-fixed-the-name-movers-direct-effect-is-compensated-downstream-on-seeds-not-used-before) |
| 2026-12-21 | [ADR-0045 run record: the 64-feature SAE preserves the model's behaviour and beats a PCA of the same size](LEDGER-ENTRIES.md#2026-12-21--adr-0045-run-record-the-64-feature-sae-preserves-the-models-behaviour-and-beats-a-pca-of-the-same-size) |
| 2026-12-21 | [ADR-0047 run record: the joint capstone model memorizes modular addition](LEDGER-ENTRIES.md#2026-12-21--adr-0047-run-record-the-joint-capstone-model-memorizes-modular-addition) |
| 2026-12-21 | [ADR-0046 run record: the pre-registered self-repair statistic has the wrong sign for a negative direct effect](LEDGER-ENTRIES.md#2026-12-21--adr-0046-run-record-the-pre-registered-self-repair-statistic-has-the-wrong-sign-for-a-negative-direct-effect) |
| 2026-12-21 | [ADR-0044 run record: restricted loss does not lead validation loss on any seed](LEDGER-ENTRIES.md#2026-12-21--adr-0044-run-record-restricted-loss-does-not-lead-validation-loss-on-any-seed) |
| 2026-12-12 | [A clean clone could not record a clean run, and one public number had no manifest](LEDGER-ENTRIES.md#2026-12-12--a-clean-clone-could-not-record-a-clean-run-and-one-public-number-had-no-manifest) |
| 2026-12-12 | [ADR-0043 run record: with dead-feature resampling the 64-feature dictionary passes on all three source models](LEDGER-ENTRIES.md#2026-12-12--adr-0043-run-record-with-dead-feature-resampling-the-64-feature-dictionary-passes-on-all-three-source-models) |
| 2026-12-12 | [ADR-0042 run record: the negative and backup name movers account for L9H6's two verdicts](LEDGER-ENTRIES.md#2026-12-12--adr-0042-run-record-the-negative-and-backup-name-movers-account-for-l9h6s-two-verdicts) |
| 2026-12-11 | [ADR-0041 run record: the 64-feature dictionary passes on two source models of three, so "robust" is withdrawn](LEDGER-ENTRIES.md#2026-12-11--adr-0041-run-record-the-64-feature-dictionary-passes-on-two-source-models-of-three-so-robust-is-withdrawn) |
| 2026-12-11 | [The record had not followed the experiments: a contradiction, a paper without Pythia, and a ratchet that missed it](LEDGER-ENTRIES.md#2026-12-11--the-record-had-not-followed-the-experiments-a-contradiction-a-paper-without-pythia-and-a-ratchet-that-missed-it) |
| 2026-12-11 | [ADR-0040 run record: attribution patching ranks GPT-2's heads like exact patching; the first manifest was dirty and was thrown away](LEDGER-ENTRIES.md#2026-12-11--adr-0040-run-record-attribution-patching-ranks-gpt-2s-heads-like-exact-patching-the-first-manifest-was-dirty-and-was-thrown-away) |
| 2026-12-10 | [ADR-0039 run record: the Pythia-70m induction head is causally used; the first two remote runs were thrown away](LEDGER-ENTRIES.md#2026-12-10--adr-0039-run-record-the-pythia-70m-induction-head-is-causally-used-the-first-two-remote-runs-were-thrown-away) |
| 2026-12-08 | [ADR-0038 run record: the sweep verdicts hold on three SAE seeds](LEDGER-ENTRIES.md#2026-12-08--adr-0038-run-record-the-sweep-verdicts-hold-on-three-sae-seeds) |
| 2026-12-08 | [ADR-0037 run record: the induction head of Pythia-70m appears between steps 512 and 1000](LEDGER-ENTRIES.md#2026-12-08--adr-0037-run-record-the-induction-head-of-pythia-70m-appears-between-steps-512-and-1000) |
| 2026-12-07 | [ADR-0036 run record: a 64-feature dictionary passes, 128 and 256 fail](LEDGER-ENTRIES.md#2026-12-07--adr-0036-run-record-a-64-feature-dictionary-passes-128-and-256-fail) |
| 2026-12-06 | [The record contradicted itself after v3.0.0: moved links, a rule stated three ways, and checks that were not what the documents said](LEDGER-ENTRIES.md#2026-12-06--the-record-contradicted-itself-after-v300-moved-links-a-rule-stated-three-ways-and-checks-that-were-not-what-the-documents-said) |
| 2026-11-21 | [ADR-0035 run record: two stages FAIL, one PASSES, and two runs were thrown away](LEDGER-ENTRIES.md#2026-11-21--adr-0035-run-record-two-stages-fail-one-passes-and-two-runs-were-thrown-away) |
| 2026-11-17 | [The record described models it never trained, and a rule nobody enforced](LEDGER-ENTRIES.md#2026-11-17--the-record-described-models-it-never-trained-and-a-rule-nobody-enforced) |
| 2026-11-12 | [The run seed did not pin the model's initial weights: two commands of one configuration disagreed](LEDGER-ENTRIES.md#2026-11-12--the-run-seed-did-not-pin-the-models-initial-weights-two-commands-of-one-configuration-disagreed) |
| 2026-11-11 | [The published verdict was not the verdict the code computes, and the run's strongest numbers were never published](LEDGER-ENTRIES.md#2026-11-11--the-published-verdict-was-not-the-verdict-the-code-computes-and-the-runs-strongest-numbers-were-never-published) |
| 2026-11-04 | [Finalization of Content Task Instrumentation](LEDGER-ENTRIES.md#2026-11-04--finalization-of-content-task-instrumentation) |
| 2026-10-25 | [The content-task instrument cannot measure its own question: wrong chance level, invalid shares, an empty candidate group, and a missing standard-geometry de-risk](LEDGER-ENTRIES.md#2026-10-25--the-content-task-instrument-cannot-measure-its-own-question-wrong-chance-level-invalid-shares-an-empty-candidate-group-and-a-missing-standard-geometry-de-risk) |
| 2026-10-22 | [The content-task run could not have produced a verdict: a KeyError, a gate with no manifest, and a probe that contradicted the addendum](LEDGER-ENTRIES.md#2026-10-22--the-content-task-run-could-not-have-produced-a-verdict-a-keyerror-a-gate-with-no-manifest-and-a-probe-that-contradicted-the-addendum) |
| 2026-10-19 | [The induction detector measured the previous-token head: every "0 / N heads" was a statement about the detector](LEDGER-ENTRIES.md#2026-10-19--the-induction-detector-measured-the-previous-token-head-every-0--n-heads-was-a-statement-about-the-detector) |
| 2026-10-14 | [The NO-GROK verdict was the metric's fault: the sparse circuit was there all along](LEDGER-ENTRIES.md#2026-10-14--the-no-grok-verdict-was-the-metrics-fault-the-sparse-circuit-was-there-all-along) |
| 2026-10-11 | [Integrity pass: the one solid finding had no manifest behind it](LEDGER-ENTRIES.md#2026-10-11--integrity-pass-the-one-solid-finding-had-no-manifest-behind-it) |
| 2026-10-08 | [Integrity pass: a paper section written ahead of its data](LEDGER-ENTRIES.md#2026-10-08--integrity-pass-a-paper-section-written-ahead-of-its-data) |
| 2026-08-02 | [Micro-Phase 8, the Evidence Pass: correct-but-unmeasured code gets measured](LEDGER-ENTRIES.md#2026-08-02--micro-phase-8-the-evidence-pass-correct-but-unmeasured-code-gets-measured) |
| 2026-08-01 | [Validity Pass: three causal claims were measuring the wrong thing](LEDGER-ENTRIES.md#2026-08-01--validity-pass-three-causal-claims-were-measuring-the-wrong-thing) |
| 2026-07-26 | [Reproducibility Audit: Real Bug Found, Claims Reconciled to Evidence](LEDGER-ENTRIES.md#2026-07-26--reproducibility-audit-real-bug-found-claims-reconciled-to-evidence) |

No entry is ever removed: the list should show whether mistakes are caught faster or pile up.

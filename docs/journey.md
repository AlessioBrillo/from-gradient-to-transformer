# The journey, in one page

The turns that changed what this repository claims, in order. Each one says what was believed,
what happened and what changed. The full record is the [Honesty Ledger](../portfolio/LEDGER.md);
the current status of every rung is in [RESULTS](../portfolio/RESULTS.md); the milestone list is
the [journal](../vault/00_meta/03_journal.md).

## 1. Start: a study vault with a ladder of experiments (2026-06-04)

Seven phases, from linear algebra to a capstone that trains a small transformer and takes it
apart. The research items are a ladder: induction heads, grokking, superposition, circuit
patching, sparse autoencoders, then a real model.

## 2. The interventions were not intervening (2026-08-01)

**Believed:** the causal claims of Rungs 1 and 4 rested on head ablation and activation patching.
**Happened:** reading the code showed the ablation zeroed a tensor already mixed across heads, the
patch never reached the residual stream, and the metric measured confidence, not correctness.
**Changed:** each intervention got a falsification test that fails on the old code, for example
"patching a run against itself changes nothing".

## 3. A number without evidence is not a result (2026-10-08 and 10-11)

**Believed:** `verify-claims` passing meant the record was backed.
**Happened:** a paper section was written ahead of its data, and the repository's "one solid
finding" turned out to have no manifest at all. Re-measured, it held, with other numbers
(<!-- manifest: results/exp1_induction_fixed_batches.json -->fixed batches memorize,
<!-- manifest: results/exp1_induction_fresh_batches.json -->fresh batches generalize).
**Changed:** the checker reads only committed manifests, and every public number carries a tag.

## 4. "No grokking" was the metric's fault (2026-10-14)

**Believed:** the model solved modular addition with a dense mechanism, not the Fourier circuit of
Nanda et al.
**Happened:** the sparsity measure called a clean sparse embedding dense, because noise spreads over
every frequency. An energy-based measure on the same protocol finds the sparse circuit on 3 of 3
seeds <!-- manifest: results/grokking_nanda_p113.json -->.
**Changed:** the flagship negative became the flagship positive, and the retraction stays visible.
See [the essay](../portfolio/essay/the-metric-that-called-a-circuit-dense.md).

## 5. The detector was measuring another head (2026-10-19 and 10-20)

**Believed:** no induction head had formed, "0 of N heads" at every scale.
**Happened:** the detector read the previous-token offset, and a test had planted the same wrong
pattern. With the right offset a head does form, and it copies by **fixed position**, not by
content: a prefix-copying head, not an induction head
<!-- manifest: results/induction_standard.json -->.
**Changed:** the claim was renamed and a second task without the positional shortcut was
pre-registered ([ADR-0033](adr/0033-content-based-induction-task.md)). Its verdicts are negative
<!-- manifest: results/induction_content.json -->. See
[a test that encodes the bug](../portfolio/essay/a-test-that-encodes-the-bug.md).

## 6. A seed that did not pin the model (2026-11-12 to 11-17)

**Believed:** the seed in a manifest determined the run.
**Happened:** the model was built before the seed was set, so two commands with one configuration
disagreed. Everything affected was run again.
**Changed:** seeding happens before construction, and the manifests were replaced
([essay](../portfolio/essay/what-a-seed-pins.md)).

## 7. A real model, with the criteria written first (2026-11-19 and 11-21)

**Believed:** tools that work on toy models should transfer to GPT-2 small.
**Happened:** the instruments match the reference implementation, but removing heads barely moves
the behaviour, under zero and under mean ablation. Patching one path at a time does find the name
movers <!-- manifest: results/gpt2_small_stage8.json -->.
**Changed:** every real-model question since is pre-registered as an ADR before the code exists,
and the failed stages are reported next to the passing one
([essay](../portfolio/essay/zero-ablation-vs-mean-ablation.md)).

## 8. The record contradicted itself (2026-12-06)

**Believed:** after `v3.0.0` the documents agreed with each other.
**Happened:** nothing was wrong with a measurement, but moved links, closed issues described as open
and one rule stated three ways were everywhere.
**Changed:** `docs-audit` became a ratchet over sentences already retracted.

## 9. When does an induction head appear, and is it used? (2026-12-08 and 12-10)

Pythia-70m's training checkpoints answer the first: the head appears early and matches by content
<!-- manifest: results/pythia_formation.json -->. Ablating it answers the second: it is causally
used, more at first than at the end of training <!-- manifest: results/pythia_ablation.json -->.

## 10. Cheap screens and fragile wins (2026-12-11)

Attribution patching ranks GPT-2's heads almost like exact patching at a small fraction of the cost
<!-- manifest: results/gpt2_atp.json -->. In the same week the sparse-autoencoder result that held
across SAE seeds **failed** on another source model, and the word "robust" was withdrawn
<!-- manifest: results/exp5_sae_n64_m1.json -->.

## 11. Two open questions closed, and the lock file (2026-12-12)

**Believed:** two things were left unexplained, and a clean clone would reproduce a clean manifest.
**Happened:** the head that one measure ranks second and another last turned out to be compensated by
the negative and backup name movers <!-- manifest: results/gpt2_l9h6_paths.json -->; dead-feature
resampling rescued the dictionary that failed
<!-- manifest: results/exp5_sae_n64_m1_r200.json -->; and the lock file was out of step, so every
clean clone recorded a dirty run. **Changed:** the gate fails when the lock drifts, and `src/` passes
`mypy --strict` as a blocking step.

## 12. Everything was green, and the paper was wrong (2026-12-23)

**Believed:** with every number checked against its record, the text could be trusted.
**Happened:** reading the paper beside its own figure showed a sentence that said the opposite, kept from the
verdict retracted in turn 4. The same reading found a threshold that the source itself would fail, a score
that measured the wrong kind of composition, invented authors in the bibliography and invented results in a
study note.
**Changed:** each number is stated once and linked, the pages were cut to what a reader needs, and the claim of
Rung 1b was tested by cutting one input at a time. It showed three circuits where the rule knew one
<!-- manifest: results/copy_channels.json -->.

## What the journey shows

Most of the turns are the same turn: a claim that passed its checks was wrong because the check
did not look at the thing claimed. The response each time was a check that does, committed next to
the fix. [Reusing the method](for-researchers.md#reusing-the-method) is that method without the experiments.

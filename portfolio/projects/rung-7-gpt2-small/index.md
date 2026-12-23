---
title: "Rung 7: The instrumentation on GPT-2 small"
description: "Run the hand-written hooks, detector and ablation on a pretrained 124M-parameter model, with the criteria frozen first"
tags: [gpt2, induction-heads, ioi, pre-registration, mechanistic-interpretability]
phase: 7
rung: 7
---

**Problem**: every other rung studies a model of at most a few million parameters trained here on a synthetic task. Do the same instruments work on a real pretrained language model, where the literature gives a reference to compare against?

**Methodology**:
- Load GPT-2 small (124M parameters, 12 layers x 12 heads) into a pure-PyTorch implementation with the repository's hookable cache (`src/models/gpt2.py`), and check it against the Hugging Face reference (stage 1, the gate).
- Run the shared induction detector on repeated random tokens and compare to the heads Wang et al. (2022) report (stage 2).
- Zero-ablate those heads and measure the in-context gain (stage 3).
- Score indirect-object prompts (stage 4) and ablate the name movers against 20 random triples of heads (stage 5).
- Stages 6 to 8 (ADR-0035): mean ablation of the induction heads (6) and the name movers (7), and one-hop direct path patching of the name movers (8).
- Stages 1 to 5 and every threshold were frozen in [ADR-0034](../../../docs/adr/0034-gpt2-small-real-model-test.md), stages 6 to 8 in [ADR-0035](../../../docs/adr/0035-gpt2-mean-ablation-and-direct-path-patching.md), before any code touched the weights.

**Key Result**:
<!-- manifest: results/gpt2_small_stage1.json -->
<!-- manifest: results/gpt2_small_stage2.json -->
<!-- manifest: results/gpt2_small_stage3.json -->
<!-- manifest: results/gpt2_small_stage4.json -->
<!-- manifest: results/gpt2_small_stage5.json -->
Four stages pass and four fail (stages 1 to 5 are ADR-0034, stages 6 to 8 ADR-0035). The implementation equals the reference. The detector, written for a 4-head toy model, ranks the two reference induction heads first and second of 144. The model solves the indirect-object task with a mean logit difference of about 2.75. The causal stages did not reproduce: ablating the two induction heads left the in-context gain unchanged while ablating the top ten removed about 77% of it (redundancy), and ablating the three name movers cut the logit difference by about 1.7%, less than random triples do at their 95th percentile. Mean ablation, which the paper used, does not change that (stages 6 and 7 fail), but one-hop path patching ranks the three name movers first, second and third by direct effect on every seed (stage 8 passes).

**Reproduce**: `uv run --extra real python -m src.experiments.exp7_gpt2_small` (about 15 minutes on CPU after a one-time weight download).

**Limitations**:
- Zero ablation is off-distribution and the paper used mean ablation; backup name movers can also compensate. A stage 5 failure is weaker evidence than a stage 1 failure, as the ADR said in advance.
- The repository does not claim the indirect-object circuit: stage 8 is one-hop direct path patching, not the multi-hop path patching of the full circuit, and stages 6 and 7 fail.
- Only the single model GPT-2 small; no other checkpoint was tried.

**Links**: [RESULTS](../../RESULTS.md), [Honesty Ledger](../../LEDGER.md), [capstone MOC](../../../07_capstone/_MOC.md).

## Rung 7 — The instrumentation on GPT-2 small (pre-registered, ADR-0034; instrument validated, causal stages not reproduced)

<!-- manifest: results/gpt2_small_stage1.json -->
<!-- manifest: results/gpt2_small_stage2.json -->
<!-- manifest: results/gpt2_small_stage3.json -->
<!-- manifest: results/gpt2_small_stage4.json -->
<!-- manifest: results/gpt2_small_stage5.json -->
<!-- manifest: results/gpt2_small_stage6.json -->
<!-- manifest: results/gpt2_small_stage7.json -->
<!-- manifest: results/gpt2_small_stage8.json -->

Every other rung here studies a model of at most 4.3 million parameters trained on a
synthetic task. This one runs the same hand-written instruments (the hook cache, the
shared attention-mass detector, head ablation) on **GPT-2 small**, 124 million
parameters, 12 layers of 12 heads, loaded from `openai-community/gpt2` into a
pure-PyTorch implementation (`src/models/gpt2.py`). The five stages, their thresholds
and their reference (Wang et al. 2022, arXiv:2211.00593) were frozen in
[ADR-0034](../../../docs/adr/0034-gpt2-small-real-model-test.md) **before any code touched the
weights**; stage 1 was amended once, before any run, because an absolute tolerance of
1e-3 is below float32 resolution on GPT-2's very large residual activations. No
threshold was changed after a number was seen. Everything ran on CPU, three seeds
where a stage uses seeds.

| Stage | Frozen criterion | Measured (mean ± std) | Outcome |
|---|---|---|---|
| 1. Parity with the Hugging Face reference (gate) | scale-normalised error at most 1e-5 on logits and on every residual stream | the largest error is about 1e-6 on 8 fixed prompts | **PASS** |
| 2. Induction heads by attention mass | heads L5H5 and L6H9 both in the top 10 of 144 and at least 0.3, on every seed | L5H5: mass 0.9291 ± 0.0006, rank 1; L6H9: mass 0.9180 ± 0.0015, rank 2 | **PASS** |
| 3. Induction heads are causally used | ablating L5H5 and L6H9 cuts the in-context gain by at least 10% | gain 12.8604 ± 0.0237 unablated, 12.9398 ± 0.0346 ablated (see text); ablating the stage-2 top 10 instead cuts it by 0.7723 ± 0.0089 | **FAIL** |
| 4. The model solves the indirect-object task | mean logit difference at least 2, positive on at least 90% of prompts | 2.7535 ± 0.1134, positive on 0.99 of 100 prompts per seed | **PASS** |
| 5. Name movers matter for that task | ablating L9H6, L9H9 and L10H0 cuts the logit difference by at least 30% and more than the 95th percentile of 20 random triples | cut by 0.0168 ± 0.0192; random-triple 95th percentile 0.1847 ± 0.0157 | **FAIL** |

**What passed.** The implementation equals the reference. On repeated random tokens the
repository's detector, written for a 4-head toy model, ranks the two induction heads the
literature reports (5.5 and 6.9) **first and second of 144** on all three seeds, at
roughly 0.93 and 0.92 of their attention mass. The next three heads by this score were
not in the reference set: 7.10 (about 0.91), 5.1 (about 0.90 to 0.91) and 7.2 (about 0.83
to 0.84), after which the mass falls to about 0.5 (10.1, 9.6, 9.9, 10.7, 5.0). The
instrument transfers to a real model, and it found more induction-like heads than the
two it was asked about. On the indirect-object prompts the model prefers the indirect
object by a mean logit difference of about 2.75 (the paper's 3.56 is on different
prompts and is not a comparison).

**What failed, and what that does and does not mean.**

- *Stage 3.* Zero-ablating heads 5.5 and 6.9 left the in-context gain **unchanged**: it
  rose by 0.6% (the relative fall, a negative number, was -0.0062 ± 0.0008; the criterion
  asked for at least 0.1), while ablating the whole stage-2 top 10 removed
  77% of it. The criterion expected a small effect and got none. The reading the data
  support is *redundancy*: at least five heads attend to the copy position about as
  strongly as 6.9 does, so removing two is compensated. It does not show that 5.5 and
  6.9 are unused.
- *Stage 5.* Ablating the three name movers cut the logit difference by about 1.7% and
  twenty random triples had a 95th percentile of about 18%, so by the frozen rule the
  name movers do **not** stand out. Two known effects could produce this and neither was
  separated here: the circuit has *backup* name movers that take over when the primary
  ones are removed, and zero ablation (used here, as in Rung 4) is off-distribution where
  Wang et al. used mean ablation. The ADR said in advance that a FAIL in this stage is
  weaker evidence than a FAIL in stage 1.

**What this establishes and what it does not.** It establishes that the hand-written
hook cache, detector and ablation machinery work on a pretrained 124-million-parameter
model and agree with the literature on *which heads attend like induction heads*. It
does **not** reproduce the causal claims about the indirect-object circuit, and the
repository does not claim that circuit. A follow-up with mean ablation and with path
patching, which is how the paper localised the name movers, was then pre-registered as
[ADR-0035](../../../docs/adr/0035-gpt2-mean-ablation-and-direct-path-patching.md) and run on
2026-11-21. Its result follows.

**Follow-up with mean ablation and one-hop path patching (ADR-0035, run 2026-11-21).** Same model and seeds; the
reference means come from three disjoint seeds (100, 101, 102). Thresholds were frozen before the run.

| Stage | Frozen criterion | Measured (mean over 3 seeds) | Outcome |
|---|---|---|---|
| 6. Induction heads are causally used (mean ablation of L5H5 and L6H9) | in-context gain falls by at least 10% and more than the 95th percentile of 20 random pairs | falls by 0.0078 (std 0.0003); random-pair 95th percentile 0.0055 | **FAIL** |
| 7. Name movers matter for the task (mean ablation of L9H6, L9H9, L10H0) | logit difference falls by at least 30% and more than the 95th percentile of 20 random triples | falls by 0.1279 (std 0.0134); random-triple 95th percentile 0.2206 | **FAIL** |
| 8. Direct effect of each head on the answer (one-hop path patching) | L9H6, L9H9 and L10H0 each among the 10 largest effects, on every seed | L9H9 rank 1 (effect 0.6819), L9H6 rank 2 (0.2337), L10H0 rank 3 (0.1821), on every seed | **PASS** |

**What this adds.** Mean ablation, the method the paper used, does not rescue stages 3 and 5: removing 5.5 and 6.9
changes the in-context gain by under 1%, and removing the three name movers lowers the logit difference by about 13%,
less than random triples reach at their 95th percentile. What does work is the direct path: path patching ranks 9.9, 9.6
and 10.0 as the three heads with the largest direct effect on the answer, in that order, on all three seeds, and the
two heads the paper reports as pushing against the correct name, 10.7 and 11.10, have negative effects (-0.3949 and
-0.1731), which is the sign check the ADR asked for. A head can have a large direct effect and still be absent from
an ablation result if other heads take over its work; backup heads of this kind are reported for this circuit, but this
run did not test for them, so that is a reading the data allow and not a result. Two stages failing and one passing
do not amount to "the circuit", and the repository does not claim it.

**Two limits of the instrument, found in review (2026-11-19).** The stage-3 "top-10" set (the manifest key
`icl_gain_drop_top10_control`) contains the two ablated heads, because stage 2 requires them to be in the top ten; it
therefore measures how large the redundant family of induction-like heads is, not whether 5.5 and 6.9 are specific, and
it carries no criterion in the ADR. And the `wall_clock_seconds` of stages 2 to 5 is the combined time of the whole
seed loop (about 15 minutes), written into each of the four manifests. The run was not repeated for either point: the
numbers above are as recorded, and the code was tightened afterwards (a context manager that always restores the
model, a rank that counts ties against the target head, the device read from the model) without changing a result.

**Reproduce**: `uv run --extra real python -m src.experiments.exp7_gpt2_small` (about 15
minutes on CPU after a one-time weight download) for stages 1 to 5, and the same command with
`--adr0035` for stages 6 to 8 (about 55 minutes on CPU, resumable seed by seed). Stages 6 to 8 were
recorded from a clean clone of commit 568747b.

## Self-repair of the name movers (ADR-0046; FAIL as written)

Pre-registered in [ADR-0046](../../../docs/adr/0046-gpt2-name-mover-self-repair.md): is the direct
effect of the three name movers compensated downstream, compared with 12 unnamed heads of layers 9
and 10? Effects are `LD(intervened) − LD(clean)` in logit units, means over three seeds with the
range in brackets.

<!-- manifest: results/gpt2_selfrepair.json -->

- L9H6: direct effect -0.642 (range -0.660 to -0.617), total effect 0.267 (range 0.239 to 0.289)
- L9H9: direct effect -1.874 (range -1.954 to -1.774), total effect -0.411 (range -0.431 to -0.395)
- L10H0: direct effect -0.501 (range -0.547 to -0.476), total effect -0.307 (range -0.322 to -0.296)

**Verdict: FAIL, as the rule is written.** The statistic is f = Σ(direct − total) / Σ|direct|, and
the ADR reads f > 0 as compensation. That holds only when the direct effect is positive, and the
name movers' is negative (removing them lowers the logit difference), so the rule gives
f = -0.85 for the name movers and +1.09 for the controls, whose direct effects are near zero and
whose ratio is noise. The sign convention is a defect of the pre-registration; the verdict stands.

Without a criterion: the table shows what the rule was meant to look for. The total effect of L9H9 is
about a quarter of its direct effect and that of L10H0 about two thirds, and L9H6's total effect has
the **opposite** sign to its direct one (ADR-0042). Summed over the three heads the total effect is
about 15% of the direct one. A rule with the sign handled correctly and a stable control would be a
new ADR with a new run. The two induction heads are not covered (see the ADR).

## Self-repair with the sign fixed (ADR-0048; PASS)

[ADR-0048](../../../docs/adr/0048-selfrepair-corrected-statistic.md) replaces ADR-0046's statistic by
`g = 1 − Σ sign(direct)·total / Σ|direct|`, which is right for either sign of the direct effect, and
keeps its thresholds. It was committed before the run and measured on seeds 3, 4 and 5, which the
first run never used: the corrected sign had been chosen after reading seeds 0 to 2, so those could
not be a verdict.

<!-- manifest: results/gpt2_selfrepair_adr0048.json -->

- Name movers: g = 0.86, so 86% of their direct effect is not visible in the full-network effect.
- 12 unnamed controls: g is negative, the opposite of hiding, and the margin over the name movers
  is 1.48 (the rule asks for 0.25). The controls' direct effects are near zero, so their g is read
  only through that margin.
- The rule also held on each of the three seeds alone.

**Verdict: PASS.** On this task the name movers' direct effect is mostly compensated downstream,
which is the account of self-repair (McGrath et al. 2023) that ADR-0035's ablation gap invited. It
shows that compensation exists, not where it comes from: the head-by-head account is
[ADR-0042](../../../docs/adr/0042-gpt2-l9h6-direct-vs-indirect.md). One model, one task, one
corruption. ADR-0046's FAIL stands as the record of the defective rule.

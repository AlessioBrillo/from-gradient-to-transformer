---
description: "Which circuit copies a repeated token, in small attention-only transformers and in Pythia-70m"
tags: [induction-heads, mechanistic-interpretability, transformer, k-composition]
phase: 1
rung: 1
---

# Rung 1: copying heads

**Question.** An induction head completes `[A][B] … [A] → [B]`: it finds the previous `A` and copies
what followed. Does one form in a two-layer attention-only transformer, and how would I know?

**Answer.** The model always learns to copy. *How* depends on the task and on the initial weights, and
two of the instruments built here to see it were wrong.

## On a periodic task the copy is positional

When the second half of a sequence repeats the first, "the token after the previous occurrence" is
always at the same distance. Heads form in the first layer on every seed and are causally used, but a
probe that permutes the second half shows that they follow the fixed offset, not the token. They are
**prefix-copying heads**, not induction heads.

| Three seeds, 3000 epochs | Value |
|---|---|
| Heads found per seed, all in layer 1 | 3 |
| Attention mass on the copy source | 0.808 ± 0.070 |
| Mass on the previous token (control) | 0.047 ± 0.025 |
| Probe: mass by position, by content | 0.809, 0.031 |
| Head ablation, path patching (logit difference) | 0.590 ± 0.140, 0.705 ± 0.041 |

<!-- manifest: results/induction_standard.json -->
<!-- manifest: results/exp4_standard.json -->

The heads are there by epoch 100 <!-- manifest: results/induction_standard_emergence.json -->.
Data regime matters more than anything else: with one fixed set of sequences the small configuration
memorizes and validates at 0.46%, with fresh ones at 53.5%, close to the most the task allows.
<!-- manifest: results/exp1_induction_fixed_batches.json -->
<!-- manifest: results/exp1_induction_fresh_batches.json -->

![Training curves and copy-offset mass of the small configuration](../../figures/exp1_training_bump.png)
<!-- manifest: results/exp1_induction_heads.json -->

## Without the shortcut, three circuits for one behaviour

[ADR-0033](../../../docs/adr/0033-content-based-induction-task.md) removes the shortcut: the repeat
distance changes inside every sequence. The model then copies by content on every seed, yet the
pre-registered rule, which looks for one head above two thresholds, confirms none. Both of its verdicts
are **NEGATIVE** and stay so.

[ADR-0051](../../../docs/adr/0051-content-copy-two-algorithms.md) asked what the circuit is, by removing
layer 1's output from one input of layer 2 at a time (Q, K, V: query, key, value). Copy accuracy:

| Seed | Intact | K only | K and V only | Without Q | Without K | Without V | Circuit |
|---|---|---|---|---|---|---|---|
| 0 | 0.997 | 0.002 | 0.964 | 0.964 | 0.100 | 0.002 | relay |
| 1 | 1.000 | 0.005 | 1.000 | 1.000 | 0.067 | 0.005 | relay |
| 2 | 1.000 | 0.951 | 0.946 | 0.948 | 0.077 | 1.000 | key only |

<!-- manifest: results/copy_channels.json -->
<!-- manifest: results/induction_content.json -->
<!-- manifest: results/exp4_content.json -->

- **Relay** (seeds 0 and 1): layer 1 writes each key token and its successor into later positions, and
  layer 2 matches and reads that copy. No head looks at the "right" position, so a detector that
  watches it sees almost nothing.
- **Key only** (seed 2): layer 2 finds the position through its key. This is how the textbook induction
  head composes.

**ADR-0051 failed on both verdicts.** I had expected relays and *pointers* (composition through the
query), because one of three older models was a pointer. Seed 2 was neither, so the key-only reading
came after the numbers and is descriptive. Six models gave three circuits.

The rule failed for a reason found on the same day. Its "K-composition score" checks whether, at the query, a
layer-1 head looks at the previous occurrence and a layer-2 head at the position after it. That is the
pattern of a *pointer*, composition through the query. It reads 0.71 on the older pointer model and 0.13 on
seed 2, which does compose through the key, against a bar of 0.40. The name was wrong, so the rule
looked for one circuit and called it another.

<!-- manifest: results/induction_content_pre_seedfix.json -->

## In a model trained on text

In Pythia-70m a head goes from no induction attention at step 512 to 0.951 at step 1000 and also matches
at varying distances ([ADR-0037](../../../docs/adr/0037-pythia-induction-formation.md)). Mean-ablating it
removes 61% of the in-context gain at step 1000 and 13% at the end of training, above random heads both
times ([ADR-0039](../../../docs/adr/0039-pythia-induction-head-ablation.md)). One training run.

<!-- manifest: results/pythia_formation.json -->
<!-- manifest: results/pythia_ablation.json -->

![Formation of the induction head across Pythia-70m checkpoints](../../figures/exp8_pythia_formation.png)

## Limits

Small models on synthetic tasks; whole-layer mean ablation, not single heads; too few models to say how
often each circuit appears. Every "0 of N heads" published before 2026-10-19 is retracted: the detector
read the previous token. That and the seeding bug are in the [Honesty Ledger](../../LEDGER.md).

**Reproduce:** `make reproduce-induction`, `make reproduce-copy-channels`, `make reproduce-pythia`.
Background: [induction heads](../../../vault/04_nlp_and_transformers/notes/induction-heads.md).

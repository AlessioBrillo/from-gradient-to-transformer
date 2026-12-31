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

## Without the shortcut, many circuits for one behaviour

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
came after the numbers and is descriptive. Six models could not say how common each circuit is.

The rule failed for a reason found on the same day. Its "K-composition score" checks whether, at the query, a
layer-1 head looks at the previous occurrence and a layer-2 head at the position after it. That is the
pattern of a *pointer*, composition through the query. It reads 0.71 on the older pointer model and 0.13 on
seed 2, which does compose through the key, against a bar of 0.40. The name was wrong, so the rule
looked for one circuit and called it another.

<!-- manifest: results/induction_content_pre_seedfix.json -->

### Thirty models

[ADR-0052](../../../docs/adr/0052-circuit-census.md) trained thirty more and labelled each without a list of mechanisms: the
label is the smallest set of layer 2's inputs that is enough for copying. All thirty copy.

| Enough | Models | Share, 95% interval | Old rule finds a head |
|---|---|---|---|
| Key and value: a relay | 17 | 57% [39–73] | 0 |
| All three | 5 | 17% [7–34] | 1 |
| Query: a pointer | 4 | 13% [5–30] | 4 |
| Key | 2 | 7% [2–21] | 0 |
| Query and value | 1 | 3% [1–17] | 0 |
| Query and key | 1 | 3% [1–17] | 1 |

<!-- manifest: results/circuit_census.json -->

![Left: copy accuracy of each model when layer 1 reaches layer 2 through some inputs only. Right: its label while it trains](../../figures/exp14_circuit_census.png)

Try it: [cut an input of any of the thirty](https://alessiobrillo.github.io/from-gradient-to-transformer/explorer/census.html).

- **No single circuit (PASS), and a rule written for one misses most (PASS):** it finds a head in 20% of models that all copy.
- **The third verdict passed too easily.** Every model got a single label, but "all three" is nearly always available and
  explains nothing. The labels that do explain cover 83%.
- **Two families** (above and below the line). In 22 models nothing works without the value; in 8 the value is not needed.
  Seen in the data, not predicted.
- **Circuits move while the behaviour stays.** Eleven models change label after epoch 250, when they already copy, and in all
  eleven the query enters. Also not predicted.

### What decides the family: the weights or the data?

[ADR-0056](../../../docs/adr/0056-what-decides-the-circuit.md) crossed 12 initial weights with 10 streams of training data and
trained the 120 models to epoch 250, where the family can already be read. All copy, and 44% do without the value.

| Cause | Verdict | p | Share of the variance, 95% interval |
|---|---|---|---|
| Initial weights | **PASS** | 0.0001 | 42% [16–74] |
| Training data | **FAIL** | 0.89 | 0% [0–17] |

<!-- manifest: results/circuit_origin.json -->

- **The weights bias the choice; they do not always make it.** Five of the twelve give the same family with every stream. The
  other seven give one family with some streams and the other with the rest.
- **No stream favours a family by itself.** The FAIL does not say that the data is irrelevant: it may matter in
  combination with the weights. What is left over belongs to the pair or to the order in which a GPU sums, and no pair was trained twice.

### What makes the circuit move?

[ADR-0057](../../../docs/adr/0057-weight-decay-and-the-drift.md) trained the thirty models again with the same seeds and no weight
decay. A model *drifts* if its accuracy without the query falls by at least 0.2 between epochs 250 and 3000.

| Thirty pairs, all copy | With weight decay 0.1 | Without |
|---|---|---|
| Models that drift | 10 | 1 |
| Models that do without the value at epoch 250 | 8 | 1 |
| Models where the old rule finds a head | 6 | 0 |

<!-- manifest: results/circuit_drift.json -->

![Left: copy accuracy without the value for each pair of initial weights and data. Right: how far each circuit moves with and without weight decay](../../figures/exp16_circuit_origin.png)

- **Weight decay drives the drift (PASS):** ten pairs drift only with it, one only without, p = 0.012.
- **It acts early too, and this was not predicted.** In seven pairs the twin without decay is already in the other family at epoch 250, and six
  of the ten drifting models are among them. There the two arms do not compare one circuit with and without decay, but two circuits. In
  the 23 pairs that start in the same family, 4 drift with decay and 1 without: too few to say.
- **So the setting chooses which circuits are seen.** Without decay 29 of 30 models need the value.

### Does decay move a circuit that has formed?

[ADR-0058](../../../docs/adr/0058-decay-on-a-settled-circuit.md) continued 28 models of the grid from epoch 250, each twice from the same
weights on the same data: with weight decay 0.1 and with none.

| 28 pairs, all copy | With decay | Without |
|---|---|---|
| Models that drift by epoch 3000 | 14 | 13 |
| Among the 18 that do without the value | 13 | 13 |
| Among the 10 that need it | 1 | 0 |
| Models where the old rule finds a head | 17 | 14 |

<!-- manifest: results/circuit_settled.json -->

- **FAIL (p = 1.0): no sign that decay moves a circuit that is already there.** Removed after epoch 250, it changes almost nothing,
  although the weights then grow to a norm of 101 instead of 30.
- **So the reading of ADR-0057 has to be narrower.** Its difference came from training without decay from the first step, which
  forms other circuits. It does not show that decay pushes a formed one.
- **Drift belongs to one family.** It was seen in the census, and here on models not looked at past epoch 250. No verdict was fixed for it.
- **A limit.** Both arms restart with an empty optimizer, and drift came sooner than in the census. The restart may itself move circuits.

## In a model trained on text

In Pythia-70m a head goes from no induction attention at step 512 to 0.951 at step 1000 and also matches
at varying distances ([ADR-0037](../../../docs/adr/0037-pythia-induction-formation.md)). Mean-ablating it
removes 61% of the in-context gain at step 1000 and 13% at the end of training, above random heads both
times ([ADR-0039](../../../docs/adr/0039-pythia-induction-head-ablation.md)). One training run.

<!-- manifest: results/pythia_formation.json -->
<!-- manifest: results/pythia_ablation.json -->

![Formation of the induction head across Pythia-70m checkpoints](../../figures/exp8_pythia_formation.png)

## Limits

Small models on synthetic tasks; whole-layer ablation, not single heads; one architecture and one
setting, so the shares belong to this case. The 120 models were read at epoch 250, not at the end. The arm with
weight decay had been seen before the rule on drift was written. Every "0 of N heads" published before 2026-10-19 is retracted: the detector
read the previous token. That and the seeding bug are in the [Honesty Ledger](../../LEDGER.md).

**Reproduce:** `make reproduce-induction`, `make reproduce-copy-channels`, `make fetch-census measure-circuit-census` (the
published weights, on a CPU), `make fetch-circuit-origin measure-circuit-origin` (the same), `make reproduce-pythia`.
Background: [induction heads](../../../vault/04_nlp_and_transformers/notes/induction-heads.md).

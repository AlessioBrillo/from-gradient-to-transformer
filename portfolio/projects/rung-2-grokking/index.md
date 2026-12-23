---
description: "A one-layer transformer learns a + b mod 113 with a handful of Fourier frequencies"
tags: [grokking, modular-addition, fourier-analysis, mechanistic-interpretability]
phase: 2
rung: 2
status: verified
---

# Rung 2: grokking modular addition

**Question.** A one-layer transformer trained on `a + b mod 113` memorizes the training equations and,
much later, suddenly solves the ones it never saw. Does it do so with the sparse Fourier circuit of
Nanda et al. (2023)?

**Answer: yes, reproduced** on their protocol and on this repository's own, three seeds each. A few
frequencies hold the computation: alone they are nearly enough, and without them nothing is left.

![Validation accuracy jumps long after training accuracy saturates](../../figures/exp2_grokking_curve.png)

| | Nanda protocol | Repository protocol |
|---|---|---|
| Validation accuracy | 0.9999 ± 0.0002 | 1.0000 ± 0.0000 |
| First epoch above 0.9 | 5919 ± 547 | 759 ± 140 |
| Frequencies holding 90% of the embedding energy, of 56 | 5.7 ± 1.2 | 8.7 ± 1.2 |
| Accuracy with **only** those frequencies | 0.993 [0.982–1.000] | 0.840 [0.703–0.988] |
| Accuracy **without** them | 0.013 [0.009–0.020] | 0.007 [0.005–0.009] |

<!-- manifest: results/grokking_nanda_p113.json -->
<!-- manifest: results/grokking_repo_p113_energy.json -->
<!-- manifest: results/grokking_key_frequencies.json -->

Chance is 0.009. A run counts as sparse when 90% of the energy sits in fewer than a quarter of the
frequencies; all six do. On the repository's protocol the tail still matters: the key frequencies alone
fall to 0.70 on one seed. You can switch the frequencies on and off in the
[interactive page](https://alessiobrillo.github.io/from-gradient-to-transformer/explorer/grokking.html).

![Accuracy against the number of frequencies kept, and removed](../../figures/exp2_frequency_ablation.png)

*Seed 0, Nanda protocol. The figure counts k and 113 − k separately, so 10 on its axis is five
frequencies.*

## Two mistakes worth knowing

- **The metric.** The first verdict here was "no Fourier circuit". It counted the frequencies needed for
  99% of the summed *magnitude*, which noise in every bin dominates: a clean five-frequency signal with
  1% noise reads as dense. Energy (squared magnitude) does not have that problem. Retracted 2026-10-14.
- **The sentence.** Until 2026-12-23 the paper, an essay and the writeup said that keeping the top 20
  frequencies drops accuracy to chance, next to this figure, which shows the opposite. The sentence had
  survived from the era of the wrong verdict. The two accuracy rows above were measured to replace
  it; they are descriptive, not pre-registered.

Both are in the [Honesty Ledger](../../LEDGER.md).

## Does the circuit form before accuracy jumps?

Not by the rule fixed in [ADR-0044](../../../docs/adr/0044-grokking-restricted-excluded-loss.md):
**FAIL** on 3 of 3 seeds. The loss restricted to the key frequencies was meant to halve before the
validation loss and halved 300 to 900 epochs after it. The rule compares each curve with its own start,
which favours the one that starts high, so it did not test the three phases Nanda et al. describe.

<!-- manifest: results/grokking_progress_p113.json -->

![Train, validation, restricted and excluded loss of seed 0](../../figures/exp2_restricted_excluded.png)

## Limits

One layer, one modulus at full scale. At P = 59, on the repository's protocol, 2 of 3 seeds are sparse:
**mixed**, not a clean replication <!-- manifest: results/grokking_p59_repo_energy.json -->. The model
reads the answer at the second operand instead of an `=` token. The dips after convergence in the first
figure are in the training loss too; their cause was not analysed.

**Reproduce:** `make reproduce-grokking` (hours on CPU; the GPU notebook is
`notebooks/kaggle_grokking_p113.ipynb`) and `make reproduce-key-frequencies` on its checkpoints.

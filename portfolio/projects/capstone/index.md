---
description: "One transformer trained on addition and copying at once: when it generalizes, and when it memorizes"
tags: [grokking, multi-task, weight-decay, mechanistic-interpretability]
phase: 7
---

# Capstone: two tasks in one transformer

**Question.** Alone, modular addition groks ([Rung 2](../rung-2-grokking/index.md)) and copying is learned quickly
([Rung 1](../rung-1-induction-heads/index.md)). Can one model learn both, and with the same circuits?

**Answer.** Yes, with enough weight decay. With too little it learns to copy and memorizes the addition table. Either
more weight decay or removing the second task cures it.

| Arm, three seeds, 20000 steps | Weight decay | Addition on new equations | Copying |
|---|---|---|---|
| Both tasks | 0.1 | 0.170 ± 0.029 | 0.503 |
| Both tasks | 1.0 | 0.995 ± 0.000 | 0.504 |
| Addition only | 0.1 | 0.993 ± 0.002 | not trained |
| Addition only | 1.0 | 0.999 ± 0.000 | not trained |

<!-- manifest: results/capstone_20k.json -->
<!-- manifest: results/capstone_wd10_joint.json -->
<!-- manifest: results/capstone_wd01_solo.json -->
<!-- manifest: results/capstone_wd10_solo.json -->

Copying near 0.50 is the ceiling: only the second half of each sequence can be predicted.
[ADR-0050](../../../docs/adr/0050-capstone-weight-decay-or-interference.md) fixed both verdicts first (**PASS**, **PASS**).
[ADR-0047](../../../docs/adr/0047-capstone-memorizes-or-never-fits.md) had shown that the failing arm really memorizes:
training accuracy 1.00 from step 2000 <!-- manifest: results/capstone_memorization.json -->.

## Is it the same circuit as alone?

Partly. By the energy rule of Rung 2 the joint model is **dense**: 90% of the energy of its number embeddings sits in 37 to
39 of 56 frequencies. But the two tasks share token ids, so that energy is not only the addition's.
[ADR-0053](../../../docs/adr/0053-capstone-causal-frequencies.md) removes frequencies instead of counting energy:

| Seed | Frequencies chosen on training equations | Accuracy with only those | Without them | Best of ten random sets | Frequencies needed for 0.9 on new equations |
|---|---|---|---|---|---|
| 0 | 5 | 0.947 | 0.291 | 0.364 | 5 |
| 1 | 4 | 0.859 | 0.198 | 0.304 | 5 |
| 2 | 4 | 0.866 | 0.200 | 0.403 | 5 |

<!-- manifest: results/capstone_causal_frequencies.json -->

**FAIL**, narrowly: the rule asked for 0.9 with the chosen frequencies on two seeds, and one has it. Four or five frequencies do
most of the work, as in Rung 2. The rest is not idle as it is there: without the main ones accuracy is still 0.20 to 0.29,
where chance is 0.009. The last column was added after the verdict.

## The mistakes worth knowing

- **A ceiling called a plateau.** The copying accuracy of 0.503 was reported as "structural" and the solution as "stuck".
- **Two probes that could not answer.** Arms of 500 steps from scratch were said to rule out interference and scheduling.
  Both tasks were still at chance in every arm.
- **A wrong expectation.** ADR-0050 argued that weight decay 0.1 is too slow for this budget. Addition alone generalizes at
  0.1.

All are in the [Honesty Ledger](../../LEDGER.md).

## What it taught

- A detector's threshold is a hypothesis, and so is the mechanism the detector assumes.
- A model you can retrain in an hour lets you ask whether a finding belongs to the task or to one initialization.
- Forming a falsifiable question is harder than running the experiment: several of my rules failed because the rule was
  wrong.

## Limits

One size (four layers, width 256, 4.3 million parameters), one learning rate, two values of weight decay, one pair of
tasks. Why the second task delays generalization is open.

**Reproduce:** the GPU notebook `notebooks/kaggle_capstone_decay.ipynb` (about 10.5 hours); configuration in
`configs/capstone.yaml`, code in `src/experiments/exp6_capstone.py`.

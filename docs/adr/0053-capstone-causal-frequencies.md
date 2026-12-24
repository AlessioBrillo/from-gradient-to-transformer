---
adr: 0053
title: Ask whether the generalizing capstone adds with a few frequencies
date: 2026-12-24
status: ACCEPTED
phase: 7
tags: [type/ledger, phase/7]
---

## Context

With weight decay 1.0 the joint capstone gets 0.995 of the held-out equations right (ADR-0050), yet 90% of
the energy of its number embeddings needs 37 to 39 of 56 frequencies: dense by the rule of Rung 2. Either the
model adds in another way, or energy is the wrong measure here, because the copying task writes in the same
embeddings and its energy counts too. This project has already published one false "dense" verdict from a
metric that counted the wrong thing. The question is causal, so it gets a causal test.

**Exploration, declared.** The procedure below was tried on the six grokking models of Rung 2, never on a
capstone model. On the protocol of Nanda et al. it selects 4, 6 and 6 frequencies, which alone give 0.97 to 1.00 on
held-out equations; without them accuracy is at most 0.03, and ten random sets of the same size reach at most
0.09. On this repository's protocol it selects 27, 6 and 11.

## Decision

### Models

The checkpoints of ADR-0050 were not kept. The arm "joint, 1.0" is trained again with the same command, seeds 0, 1
and 2, and the weights at step 20000 are saved.

### Measure

The number embeddings (rows 0 to 112) are filtered to a set of frequencies plus the constant term; a frequency
means the pair k and 113 − k. Everything else in the model is untouched. For each seed:

1. drop each of the 56 frequencies alone and record the loss on the **training** equations;
2. order the frequencies by that loss, largest first;
3. `n_causal` is the smallest number of leading frequencies that alone give training accuracy of at least 0.9;
4. on the **held-out** equations, measure accuracy with only those (`keep`), without them (`drop`), and with ten
   random sets of the same size.

### Instrument gate

On the three Nanda-protocol models the procedure must give `n_causal` of at most 13 and `keep` of at least 0.9. Each
retrained capstone model must reach 0.9 on held-out equations with its embedding untouched. Otherwise no verdict.

### Verdict

A seed is **sparse in function** if `n_causal` is at most 13 (fewer than a quarter of 56, the bound of Rung 2),
`keep` is at least 0.9 and `drop` is at most 0.5. **PASS** if at least 2 of 3 seeds are.

A PASS means that energy misled us here for a second reason: it measured a shared embedding. A FAIL means that the
addition is not carried by a few embedding frequencies in this model. It does not say how it is carried.

*Added before any capstone model was measured, 2026-12-24.* A test with a planted circuit showed a third case: if
several small sets are each enough, `keep` passes and `drop` does not. The verdict is still FAIL, but it is then
reported as **redundant**, not as an addition spread over many frequencies.

### Reported without a verdict

The energy rule on the same weights, the share of energy held by the causal frequencies, and the largest accuracy
among the random sets.

### Limits

Only the input embedding is filtered, not the later layers. The order comes from dropping one frequency at a time,
so a set that works only together can be missed. Three seeds, one configuration.

## What would change this ADR

Nothing after the run. A correction is a new dated ADR that supersedes this one.

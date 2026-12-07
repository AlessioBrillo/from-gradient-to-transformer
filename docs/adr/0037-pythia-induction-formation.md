---
adr: 0037
title: Ask when induction heads form during the training of Pythia-70m, and whether they match by content
date: 2026-12-07
status: ACCEPTED
phase: 5
tags: [type/ledger, phase/5]
---

## Context

Rung 1 found that its small model copies by a **fixed offset**, because the periodic task allowed
it (ADR-0032, ADR-0033). ADR-0034 showed that the same instrument ranks the two literature
induction heads of GPT-2 small first and second. Neither says anything about **training**: when do
such heads appear in a model trained on text, and are they content-based from the start? Pythia
publishes intermediate checkpoints, so the question can be asked without training anything. This
ADR is committed before the experiment module exists and before any checkpoint is measured.

## Decision

### Fixed configuration

- Model: `EleutherAI/pythia-70m-deduped`, loaded with Hugging Face `GPTNeoXForCausalLM`
  (`attn_implementation="eager"`). There is **no hand-written port** of this architecture; only the
  attention probabilities and logits of the reference implementation are measured.
- Twenty checkpoints, by training step: 0, 1, 4, 16, 64, 128, 256, 512, 1000, 2000, 3000, 4000,
  5000, 6000, 8000, 11000, 16000, 33000, 66000 and 143000.
- Three sequence seeds (0, 1, 2); token ids drawn uniformly from 100 to 50099.
- **Periodic sequences**: 100 per seed, a 50-token random prefix repeated once
  (`induction_sequences`).
- **Variable-distance sequences**: 100 per seed, the ADR-0033 generator with length 64, key 36 and
  4 copy blocks of 5 (`TaskSpec.variable`).

### Measures per checkpoint and seed

1. `periodic_mass`: the largest, over the 48 heads, attention mass on the induction key of the
   periodic sequences (the Rung 1 definition).
2. `content_mass`: for the **same head**, the mass on "the token after the previous occurrence of
   the same token" in the variable-distance sequences.
3. `icl_gain`: mean loss on the first copy minus mean loss on the second (ADR-0034's definition).

### Verdicts

The **formation checkpoint** of a seed is the first checkpoint where `periodic_mass` is at least
**0.3** (the threshold of Rung 1 and ADR-0034).

- **Formation** passes for a seed if a formation checkpoint exists and the largest increase of
  `icl_gain` between two consecutive listed checkpoints ends at most **one** list position away
  from it.
- **Content-based** passes for a seed if a formation checkpoint exists and, at that checkpoint,
  `content_mass` is at least **0.5** times `periodic_mass`.

Each verdict is **PASS** only if it passes on all three seeds, otherwise **FAIL**. Reported without
a criterion: the three measures at every checkpoint and the identity of the best head.

### What a result does and does not say

- One model, one training run: the three seeds vary the **sequences**, not the training. Nothing
  here supports a claim about induction heads in general.
- The two tasks have different lengths and distances, so the ratio in the second verdict is a
  coarse test of content matching, not a decomposition of the head.
- The measures are attention patterns and a behavioural loss. No ablation or patching is run, so
  nothing here is causal.
- A FAIL is published as such.

## What is reported

The manifest `results/pythia_formation.json` (written from a clean clone, `git_dirty: false`), a
figure of the three measures against training step, a Ledger entry and a Rung 1c row in
`portfolio/RESULTS.md`.

## What would change this ADR

Nothing after the first run. A correction is a new dated ADR that supersedes this one.

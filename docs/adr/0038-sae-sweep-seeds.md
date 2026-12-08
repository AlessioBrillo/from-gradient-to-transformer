---
adr: 0038
title: Repeat the ADR-0036 dictionary-size sweep with two more SAE seeds
date: 2026-12-07
status: ACCEPTED
phase: 5
tags: [type/ledger, phase/5]
---

## Context

ADR-0036 ran on one SAE seed (42): the 64-feature dictionary passed and the 128- and 256-feature
ones failed. It says itself that one seed cannot support "robust across seeds". This ADR is
committed before any run of the new seeds. ADR-0036 and its verdict are not modified.

## Decision

Run N = 64, 128 and 256 with SAE seeds **43 and 44**, changing nothing else in the ADR-0036
configuration (same source checkpoint, activations, loss, learning rate and epochs). One manifest
per size and seed, `results/exp5_sae_n<N>_s<seed>.json`, from a clean clone (`git_dirty: false`).

### Verdict

A size **passes on a seed** by the three ADR-0036 criteria (dead rate at most 0.25, variance
explained at least 0.99, L0 at most 32). A size is **robust** if it passes on all of seeds 42, 43
and 44. The 64-feature result is called robust or not robust accordingly; a size that passes on
some seeds and not others is reported as seed-dependent.

### Limits

Still one source checkpoint, and the 512 reference stays a single seed.

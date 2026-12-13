---
adr: 0043
title: Ask whether resampling dead features rescues the 64-feature dictionary on source model 1
date: 2026-12-12
status: ACCEPTED
phase: 5
tags: [type/ledger, phase/5]
---

## Context

ADR-0041 found that the 64-feature dictionary of ADR-0036 passes on the residual stream of source
model seed 0 and seed 2 and **fails** on seed 1, with a dead rate of 0.328 against a ceiling of
0.25. Two explanations are open: the SAE training gets stuck with dead features on that model, or
that model's stream cannot use 64 features. Resampling dead features (Bricken et al. 2023) is the
standard remedy for the first. This ADR is committed before the resampling code exists.

## Decision

### Intervention

SAE training gains `--resample-dead-every N` (epochs), off by default so that earlier manifests
stay reproducible. This ADR uses **N = 200**, so resampling happens after epochs 200, 400, 600
and 800 of 1000, never after the last. At each resampling:

- a feature is dead if it fired on fewer than 1e-4 of the inputs of the epoch just finished (the
  threshold of `analyze_features`);
- 8192 inputs are drawn from the dataset, and each dead feature takes one of them, without
  replacement, with probability proportional to the squared per-input reconstruction MSE;
- its decoder column becomes that input minus `b_dec`, at unit norm; its encoder row the same
  direction at 0.2 times the mean norm of the live encoder rows; its bias 0;
- the Adam moments of exactly those rows and columns are set to zero.

This adapts Bricken et al., who resample on a step schedule over a much longer window.

### Runs

Everything else is the ADR-0036 configuration (64 features, the same harvest, loss, learning rate
and epochs), one manifest per run from a clean clone (`git_dirty: false`):

| Source model | SAE seeds with resampling | Without resampling |
|---|---|---|
| 1 | 42, 43, 44 | 43 and 44 are run here; 42 is ADR-0041 |
| 0 | 42 | ADR-0036 |
| 2 | 42 | ADR-0041 |

Manifests: `results/exp5_sae_n64_m1_r200.json`, `..._s43_m1_r200.json`, `..._s44_m1_r200.json`,
`exp5_sae_n64_r200.json`, `exp5_sae_n64_m2_r200.json`, and the baselines
`exp5_sae_n64_s43_m1.json`, `exp5_sae_n64_s44_m1.json`.

### Verdict

A run passes by the three ADR-0036 criteria (dead rate at most 0.25, variance explained at least
0.99, active features per input at most 32).

**PASS** if with resampling model 1 passes on at least **2 of the 3** SAE seeds **and** models 0
and 2 still pass. Otherwise **FAIL**.

The reading, fixed now: a PASS says the dependence on the source model was an SAE training
problem that resampling removes on this task. A FAIL says resampling does not remove it. If model
1 also passes without resampling on seeds 43 and 44, the ADR-0041 failure was specific to SAE
seed 42 and a PASS is reported as not attributable to resampling.

### Limits

Three models of one run, one task, one resampling schedule. Passing says nothing about whether the
features mean anything.

## What is reported

The manifests, a Ledger entry, and the Rung 5 section of `portfolio/RESULTS.md`.

## What would change this ADR

Nothing after the first run. A correction is a new dated ADR that supersedes this one.

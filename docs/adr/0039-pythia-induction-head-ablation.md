---
adr: 0039
title: Ask whether the induction head found in Pythia-70m is causally used
date: 2026-12-08
status: ACCEPTED
phase: 5
tags: [type/ledger, phase/5]
---

## Context

ADR-0037 found an attention head in Pythia-70m that matches the induction pattern from training
step 1000, but it measured attention patterns and a behavioural loss only: nothing there is
causal. This ADR asks whether removing that head changes the behaviour. It is committed before
the experiment module exists and before any ablated checkpoint is measured.

## Decision

### Fixed configuration

- Model, tokens, sequence seeds and `icl_gain` as in ADR-0037: `EleutherAI/pythia-70m-deduped`,
  eager attention, evaluation seeds 0, 1, 2, 100 periodic sequences per seed.
- Two checkpoints, each with the head that `results/pythia_formation.json` reports as best on
  every seed: **step 1000, layer 3 head 6** and **step 143000, layer 3 head 1**. The heads are
  read from that record, not searched for again.
- The device is whatever the run has (a free Kaggle GPU, or CPU); the manifest records it.

### Mean ablation

As in ADR-0035: the output of a head is its attention-weighted values before the output
projection (here, its slice of the input of `attention.dense`). Mean ablation replaces that
slice with its mean over a reference set, taken position by position. The reference set is 300
periodic sequences drawn from seeds 100, 101 and 102, disjoint from the evaluation seeds.

### Verdict, one per checkpoint

The **fall** of a head is the relative fall of `icl_gain` when that head is mean-ablated.
A checkpoint is **PASS** if, averaged over the three evaluation seeds, **both**:

- the fall of the tested head is at least **10%**, and
- it exceeds the 95th percentile of the falls from **20 random single heads** (generator seed
  1234, drawn without replacement from the 47 other heads; the percentile is taken per seed and
  then averaged).

Otherwise **FAIL**. Reported without a criterion: the fall under **zero** ablation of the same
head, and the unablated and ablated `icl_gain`.

### What a result does and does not say

- One model, one training run: the seeds vary the sequences, not the training.
- A PASS says the head is used by the in-context gain, not that it is the only head that is.
- A FAIL can mean redundancy (other heads do the same job) as well as irrelevance. It is
  published as a FAIL either way.

## What is reported

The manifest `results/pythia_ablation.json` (from a clean clone, `git_dirty: false`), a Ledger
entry and the Rung 1c section of `portfolio/RESULTS.md`.

## What would change this ADR

Nothing after the first run. A correction is a new dated ADR that supersedes this one.

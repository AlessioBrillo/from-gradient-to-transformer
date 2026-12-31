---
adr: 0059
title: Accept two files of weights marked dirty by the run's own logs, if a clean run repeats them
date: 2026-12-31
status: ACCEPTED
phase: 7
tags: [type/ledger, phase/7]
---

## Context

The notebook that trained the two arms of ADR-0058 wrote `branch-decay.log` and `branch-none.log` inside the cloned repository before training.
Git listed them as untracked, so both files of weights carry `git_dirty = True`, and the measuring code refuses such files. At the end of the
run the repository on Kaggle was compared with tag `adr-0058-run`: all 566 tracked files were equal, and the only additions were the two logs.
No accuracy of the trained models had been measured when this was written.

## Decision

Both arms are trained again from a clean clone of the tag, stopped at epoch 300 of the same schedule, on the same kind of GPU.

**Accept** `circuit_branch_decay.pt` (SHA-256 `34b7ddc72ef583ff97161be505ec9a765d02a6dbbdcbb8466dd24d44def26040`) and
`circuit_branch_none.pt` (`4b91d46645eafce1dd2b0cce8355b36c88429c40d54eb8b29d12317186ff875e`) only if the clean run records
`git_dirty = False` and every tensor of both arms at epochs 250 and 300 equals theirs, bit for bit. Otherwise both are discarded and the run of
ADR-0058 is repeated.

The exception is for these two files, identified by hash. The rule against dirty trees stays.

## Limits

The clean run repeats 50 of the 2750 epochs. That the rest ran the same code rests on the comparison of the files with the tag.

## What would change this ADR

Nothing after the run. A correction is a new dated ADR that supersedes this one.

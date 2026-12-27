# Status

Where the work stands. The scientific status of every rung is in
[RESULTS](../portfolio/RESULTS.md); this page is for whoever maintains the repository.

## Gate

- First green run recorded 2026-10-16 (lint, vault-check, test-cov 393 passed, verify-claims=0).
- 2026-12-21 (v3.6 workstreams A and C, the gate's steps run separately because `ci-local` ran out of
  memory): 847 passed, 1 skipped, coverage 74.25%, paper, markdown-lint and commitlint green.
- `uv run` of mypy was once blocked on the maintainer's host by an Application Control policy; it ran there
  on 2026-12-23.

- Since v3.8.0 `ci-local` runs on the release commit, and its result is the `ci/local` status of that commit on GitHub.

## Open

- Two patterns of the circuit census (ADR-0052) were not predicted: the two families, and circuits that change during
  training. The next version asks what decides the first and what drives the second, under rules fixed first.
- Rungs 3 to 6 and the capstone are finished: no new experiments are planned on them.
- `portfolio/paper/workshop.tex` is a draft; no 2027 call was open when it was written.
- The Phase 4 gate proof and the nine exercises written by the assistant have to be solved by the owner
  ([your turn](../vault/00_meta/07_your-turn.md)).
- Several exercises and proofs labelled `user` had their code rewritten in the review of 2026-12-27 (each says so). Whether
  the label should become `co` is for the owner to decide.
- PCA and boosting exercises (Phase 2, 03 and 04) state the tasks but hold no solution.

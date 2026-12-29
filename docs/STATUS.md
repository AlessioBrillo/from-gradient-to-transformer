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

- Rung 1b: does weight decay move a circuit that has already settled? ADR-0057 could not separate that from its effect on which
  circuit forms. It needs thirty models branched at epoch 250.
- Rungs 3 to 6 and the capstone are finished: no new experiments are planned on them.
- `portfolio/paper/workshop.tex` is a draft. A fitting call is open:
  [Workshop on Interpretability in Progress, ICLR 2027](https://science-of-unfinished-models.github.io/), 5 or 9 pages, due 2027-02-01. It
  does not allow AI-generated papers and asks for disclosure of AI use: much of this draft's prose was written with a coding agent, so the
  owner has to write the submitted text.
- The Phase 4 gate proof and the nine exercises written by the assistant have to be solved by the owner
  ([your turn](../vault/00_meta/07_your-turn.md)).
- Several exercises and proofs labelled `user` had their code rewritten in the review of 2026-12-27 (each says so). Whether
  the label should become `co` is for the owner to decide.
- PCA and boosting exercises (Phase 2, 03 and 04) state the tasks but hold no solution.

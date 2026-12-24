# Status

Where the work stands. The scientific status of every rung is in
[RESULTS](../portfolio/RESULTS.md); this page is for whoever maintains the repository.

## Gate

- First green run recorded 2026-10-16 (lint, vault-check, test-cov 393 passed, verify-claims=0).
- 2026-12-21 (v3.6 workstreams A and C, the gate's steps run separately because `ci-local` ran out of
  memory): 847 passed, 1 skipped, coverage 74.25%, paper, markdown-lint and commitlint green.
- `uv run` of mypy was once blocked on the maintainer's host by an Application Control policy; it ran there
  on 2026-12-23.

- v3.8.0: `ci-local` runs on the release commit, and its result is the `ci/local` status of that commit on GitHub.

## Open

- Authorship: 51 exercises and proofs have no label (`python scripts/authorship_table.py`), and the Phase 4
  gate proof has to be redone by the owner ([your turn](../vault/00_meta/07_your-turn.md)).
- The December 2026 technical review covered every note, not the exercises and proofs.

# Status

Where the work stands. The scientific status of every rung is in
[RESULTS](../portfolio/RESULTS.md); this page is for whoever maintains the repository.

## Gate

- First green run recorded 2026-10-16 (lint, vault-check, test-cov 393 passed, verify-claims=0).
- 2026-12-21 (v3.6 workstreams A and C, the gate's steps run separately because `ci-local` ran out of
  memory): 847 passed, 1 skipped, coverage 74.25%, paper, markdown-lint and commitlint green.
- `uv run` of mypy was once blocked on the maintainer's host by an Application Control policy; it ran there
  on 2026-12-23.

- 2026-12-23 (v3.8 branch, steps run separately): 860 passed, 1 skipped, coverage 74%; mypy, ruff, paper,
  markdown-lint and the record checks green. `ci-local` itself has not been run on this branch.

## Open

- ADR-0049 (SAE features) is still pending. A third attempt was stopped on 2026-12-23 at 34% of the first model,
  because the host was out of memory. On an idle machine, from a clean tree: `make reproduce-sae-features`.
- Authorship: 51 exercises and proofs have no label (`python scripts/authorship_table.py`), and the Phase 4
  gate proof has to be redone by the owner ([your turn](../00_meta/07_your-turn.md)).
- Technical review of the notes covered Phase 4 and the grokking note only.

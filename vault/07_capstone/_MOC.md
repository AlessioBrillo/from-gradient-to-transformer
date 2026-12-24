---
tags: [type/moc, phase/7, capstone, state/review]
---

# Phase 7 · Capstone — MOC

Index and links for the capstone phase. Detailed plan: [[vault/07_capstone/README]].

## Key documents
- [Archived process history](https://github.com/AlessioBrillo/from-gradient-to-transformer/blob/v3.5.0/archive/process/README.md) — the dated session notes of the micro-phase process (shakedown, retune, positive-control runs). Frozen and not current: the status below and in [[portfolio/RESULTS]] supersedes them.
- [[vault/07_capstone/checklist|Capstone checklist]] — phase items and the stamped gate.
- [[vault/07_capstone/design|Capstone design]] — the joint-training pipeline: model, tasks, instrumentation, analysis chain, honest limits.
- [[vault/07_capstone/README|Capstone README]] — full pipeline overview, experiment ladder
- [[vault/07_capstone/writeup]] — what the capstone taught, in one page

## Experiment ladder

The status of every rung is generated from the run records in [[portfolio/RESULTS]]; the pages are in the
[rung index](../../portfolio/projects/README.md). Rung 6 was first planned as automated circuit discovery; its
placeholder drew random numbers and was deleted on 2026-08-01. It is now attribution patching.

## Capstone research notes
- [[vault/07_capstone/notes/variable-distance-induction-preregistration|Variable-Distance Induction Task — Pre-Registration]] — the frozen task, thresholds, budget and decision rule for issue #200.

## Source code
Core implementations live in the root `src/` directory, not in `vault/07_capstone/src/`:
- `src/models/decoder_only_transformer.py` — full DecoderOnlyTransformer with RoPE, RMSNorm, hookable cache
- `src/experiments/` — the 5 remaining experiment runners with CLI, training, analysis, and plotting

## Links
- ⬅️ [[vault/00_meta/00_home|Home]]
- 🔬 `src/experiments/` — shared experiment code
- 📚 [[portfolio/RESULTS]] — headline results table

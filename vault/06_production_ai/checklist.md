---
tags: [type/moc, phase/6, state/review]
---

# Checklist — Phase 6 · Production AI (reframed: Reproducible Research Infra)

Operational subset of the [[vault/00_meta/02_skill-tree|skill tree]]. Check an item only with an exercise **+** linked proof. Detailed items: [[vault/00_meta/01_roadmap]].

**Reframing:** The infrastructure serves the research goal — making every result auditable, extendable, and trustworthy. "Production AI" here means production-quality *research*, not product deployment.

## Phase gate
- [ ] **Proof passed** → I can move to the capstone.

## Research Infrastructure
- [~] **Reproducibility harness:** global seed control, deterministic flags, pinned env
  (`uv.lock`) — pre-existing; multi-seed runner + provenance manifests
  (`src/experiments/runner.py`, `src/results.py`, `make verify-claims`) added 2026-08-02,
  wired into exp1/exp3/exp4. See
  [[vault/06_production_ai/notes/results-manifests-and-provenance]],
  [[vault/06_production_ai/notes/multi-seed-experiment-design]].
- [-] **Experiment tracking:** (descoped 2026-10-11: no credentials; manifests on disk) W&B for loss curves, progress measures, hyperparameter sweeps
- [~] **`make reproduce` for every experiment** — pre-existing target regenerates all
  figures; `make reproduce-multiseed` (exp1/exp3/exp4) added 2026-08-02, not yet exp2/exp5.
- [x] **CI for research:** the Woodpecker pipeline (`.woodpecker/ci.yml`) is the only gate:
  lint, vault check, mypy, tests with a coverage floor, reference and claim audits, paper build,
  markdown lint and commit-message lint. GitHub Actions only deploys the site (`pages.yml`).
  Exercise: [[vault/06_production_ai/exercises/ex-05-falsify-the-figure-gate]]; proof: [[vault/06_production_ai/proofs/reproducible-from-clean-clone]].
- [x] **Figure generation scripts:** every figure has a deterministic generating script;
  `portfolio/figures/` established as the committed curated set (12 figures tracked since
  Micro-Phase 13, PR #38), enforced mechanically by `make verify-claims` (existence +
  git-tracking check added 2026-08-07, Micro-Phase 12 Step 1). All sections carry their
  manifest tags: Rung 2 (`results/grokking_nanda_p113.json`), Rung 5
  (`results/exp5_real_activations.json`), Rung 1 content
  (`results/induction_content_derisk_standard.json`, gate manifest).
- [-] **Feature dashboard deployment:** (descoped 2026-10-11: no confirmed head) Hugging Face Spaces for SAE feature browser
- [x] **Mini-paper workflow:** LaTeX template, `make paper` (added 2026-08-08), citation
  management — `portfolio/paper/main.tex` + `references.bib` scaffold added 2026-08-02;
  prose written from manifests (first full draft 2026-09-17), bibliography wired and guarded
  in CI (the `paper-check` step fails on an unreferenced `references.bib`), and the PDF is compiled
  into the site deploy (`pages.yml`, 2026-10-12) so the paper actually ships.

## Light Touch (context)
- [-] Data versioning (descoped 2026-10-11: all data synthetic, seed-controlled) (DVC / lakeFS) — for large activation datasets
- [-] Containerization (descoped 2026-10-11: uv.lock + clean-clone proof sufficient) (Docker) — for reproducible experiment environments
- [-] System design doc (descoped 2026-10-11: captured in descope register) — for the capstone pipeline
- [-] Security / privacy / governance (descoped 2026-10-11: no PII) — GDPR compliance, PII handling in datasets

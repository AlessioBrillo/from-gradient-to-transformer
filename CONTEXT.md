# CONTEXT — From Gradient to Transformer to Circuit

Single-context domain map for this repo. Read this before touching `src/`, the
capstone, or any portfolio number. Vocabulary here is canonical: use these terms,
not synonyms.

## What this repo is

An Obsidian learning vault bolted to a working mechanistic-interpretability
research codebase. The thesis: train a small decoder-only transformer from
scratch, then reverse-engineer what it actually learned, with **every public
number traced to a committed run manifest**.

## Vocabulary

| Term | Meaning here |
|---|---|
| **Rung** | One experiment on the capstone ladder (1–7; ACDC, the original Rung 6, descoped 2026-08-01; Rung 6 is now attribution patching). Lives in `src/experiments/expN_*.py`. |
| **Manifest** | `results/<experiment>.json` written by `src/results.py::ResultsManifest`. Carries seeds, args, per-seed metrics, aggregate (mean/std/min/max/n), wall clock, git SHA + dirty flag, device, param count. |
| **Ledger** | `portfolio/LEDGER.md` — the Honesty Ledger. Audit findings, retractions, and pending items. The authority on what is true. |
| **Claim** | Any public number. A claim is *backed* only if a `<!-- manifest: ... -->` tag in a tracked document resolves to a tracked, non-empty manifest. `make verify-claims` enforces this. |
| **verify-claims** | `python -m src.results verify`. Enforces: tag resolves, manifest seeded, aggregate non-empty, figures exist and are tracked, every manifest is cited. It does **not** parse prose numbers; `scripts/docs_audit.py` checks the sentences around the tags against a pinned list of retracted claims. |
| **Quick / Standard scale** | `--quick` is a smoke config (minutes, CPU). `--standard` is the canonical config recorded in the Makefile — the single source of truth for "standard scale". |
| **Grokking (REPRODUCED)** | A run reaching val accuracy ~1.0 with a **sparse** Fourier embedding (the Nanda et al. circuit). The Rung 2 verdict since 2026-10-14, measured by the energy metric. The 2026-08-11 NO-GROK label was an L1-metric artifact — retracted; see the Honesty Ledger. |
| **energy_sparse** | The post-audit sparsity criterion: whether the frequencies holding 90% of the embedding *energy* number < P/2. Replaces the L1-mass k99, which misclassifies noisy sparse embeddings as dense (audit 2026-10-08; reversal 2026-10-14). |
| **Induction head** | An attention head attending from the current query `q` to the token **after the previous occurrence of the current token** — on this repo's `prefix + prefix` task, the key `q-(L-1)`. Detected by the shared detector (`src/experiments/induction_detection.py`): induction mass ≥ 0.3 **and** a K-composition score ≥ 0.4 with an earlier layer. The previous "diag+1" detector measured `q-1` (the previous token) and the "0/8" counts it produced were retracted on 2026-10-19 — see the Honesty Ledger. |
| **Prefix-copying head** | What the standard-scale run actually found (2026-10-20): 3 heads per seed with a copy-offset mass of 0.81, all in the first layer, K-composition 0.08 — and the dissociation probe puts the copy on the **fixed offset**, not on the previous occurrence of the same token. On a perfectly periodic task the two are the same function in-distribution; only the probe (a second half that is a permuted copy of the prefix) can tell them apart, and it says the copy is positional. |
| **Variable-distance task** | The content-based task of ADR-0033: a key of distinct tokens, verbatim copy blocks whose source windows and positions are resampled per sequence, so the distance between a token and its previous occurrence changes from block to block. The best single fixed offset explains 0.155–0.165 of its copy queries (measured on the run), so a fixed-offset head cannot solve it and the content hypothesis is testable. `src/experiments/induction_tasks.py`. Run on GPU 2026-11-09 and again 2026-11-17 after the seeding fix: the copy is content-based on 3/3 seeds (0.9968–0.9997 against the fixed-offset baseline), the per-head confirmation fires on 0/3 seeds (it fired on 1/3 before the fix), and the circuit is one head on one seed and a distributed group on the others. |
| **Two verdicts** | The content task publishes **two** verdicts, never one: the **pre-registered** one (the training run alone — criterion 7 was not part of it) and the **causal addendum** (the same run plus the cascade that measures criterion 7, executed later, at another commit, and declared as such in the artifact's provenance). `src/experiments/content_verdict.py`, schema `content-verdict/2`. |
| **Copy query** | A position `q` where "copy the token that followed the previous occurrence" is the right answer: `tokens[q+1] == tokens[prev(q)+1]`. Derived from the tokens alone, so the detector never has to trust the generator. |
| **Superposition** | More features than dimensions, represented as non-orthogonal directions. Rung 3 reproduces its phase transition (10/20 features represented when dense, 20/20 when sparse). |
| **k₉₀ / k₉₉** | Number of Fourier frequencies needed to hold 90% / 99% of embedding energy. The sparsity criterion is the energy one (`k₉₀ < P/2`, see **energy_sparse**); `k₉₉` is the retracted L1-mass variant and is kept only to explain the 2026-10-14 reversal. |
| **P** | Modulus of the modular-addition task (P=113 is the flagship scale). |

The manifests behind the terms above: **Induction head** and **Prefix-copying
head** <!-- manifest: results/induction_standard.json -->, **Variable-distance
task** <!-- manifest: results/induction_content.json -->, **Grokking**
<!-- manifest: results/grokking_nanda_p113.json -->.

## Rung → module map

This table is a summary. `portfolio/RESULTS.md` is the single source of rung status; when the two differ, RESULTS wins and this table is the bug.

| Rung | Module | Status |
|---|---|---|
| 1 Prefix-copying heads | `src/experiments/exp1_induction_heads.py` | **A head forms at standard scale (GPU, 3 seeds, 2026-10-20)**, causal interventions land (ablation 0.59, path patching 0.71), but the copy is *positional*. On the content-based task (ADR-0033) both verdicts are **NEGATIVE** on 3/3 seeds. Details: `portfolio/RESULTS.md` |
| 2 Grokking (flagship) | `src/experiments/exp2_grokking.py` | **REPRODUCED 2026-10-14**: sparse circuit on the Nanda protocol and the repo protocol, GPU, 3 seeds each |
| 3 Superposition | `src/experiments/exp3_superposition.py` | **Fully reproduced** (the first rung to be; Rung 2 followed on 2026-10-14) |
| 4 Circuit patching | `src/experiments/exp4_circuit_patching.py` | **The cascade ran end to end on Rung 1's own checkpoint**: head ablation 0.5895 ± 0.1405, path patching 0.7052 ± 0.0411 — on a prefix-copying head, so it validates the method, not yet an induction circuit |
| 5 SAE dashboard | `src/experiments/exp5_sae_dashboard.py` | Synthetic reproduces; on real activations the dictionary is sparse (L0 3.7%) but with 66% of 512 features dead; in the ADR-0036 sweep (three seeds) a 64-feature dictionary passes, 128 and 256 fail; on two other source models (ADR-0041) 64 features pass on one and fail on the other; with dead-feature resampling (ADR-0043) they pass on all three |
| 6 Attribution patching | `src/experiments/exp10_gpt2_atp.py` | Pre-registered (ADR-0040), run 2026-12-11: **PASS**, the estimate ranks GPT-2's heads like exact patching (Spearman 0.964). ACDC itself stays descoped (2026-08-01) |
| 7 GPT-2 small | `src/experiments/exp7_gpt2_small.py`, model in `src/models/gpt2.py` | Pre-registered (ADR-0034), run 2026-11-17: parity, induction-head ranking and the indirect-object task pass; the ablation stages (the two induction heads, the three name movers) do **not** reproduce under zero or mean ablation (ADR-0035, run 2026-11-21), while one-hop path patching ranks the three name movers first to third |
| 1c Formation in Pythia-70m | `src/experiments/exp8_pythia_formation.py` | Pre-registered (ADR-0037), run 2026-12-08: both verdicts pass; the head is causally used (ADR-0039, run 2026-12-10, PASS at both checkpoints); one training run |

The manifests behind that table, one per rung: Rung 1c
<!-- manifest: results/pythia_formation.json -->,
<!-- manifest: results/pythia_ablation.json -->, Rung 1
<!-- manifest: results/induction_standard.json -->, Rung 2
<!-- manifest: results/grokking_nanda_p113.json -->, Rung 3
<!-- manifest: results/exp3_superposition.json -->, Rung 4
<!-- manifest: results/exp4_standard.json -->, Rung 5
<!-- manifest: results/exp5_real_activations.json -->, Rung 1b content task
<!-- manifest: results/induction_content.json -->, Rung 1b causal addendum
<!-- manifest: results/exp4_content.json -->, Rung 7
<!-- manifest: results/gpt2_small_stage2.json -->, Rung 6
<!-- manifest: results/gpt2_atp.json -->.

Shared model: `src/models/decoder_only_transformer.py` (RMSNorm + RoPE + causal
multi-head attention + KV cache), used by `exp6` (capstone). Rung 1 uses
`src/models/attention_only_transformer.py`, Rung 2
`src/models/one_layer_transformer.py`, Rung 7 `src/models/gpt2.py`; Rungs 3 and
5 define their small autoencoders in their own experiment module.

## Repo map

```
CONTEXT.md            ← this file
docs/adr/             ← dated architecture/research decisions (0031 onward)
archive/process/      ← frozen process history: micro-phase roadmaps, ledger ADRs 0001–0030
portfolio/LEDGER.md   ← Honesty Ledger: the authority on what is true
portfolio/RESULTS.md  ← per-rung status and numbers
src/results.py        ← manifests + verify-claims
src/experiments/      ← one module per rung
scripts/              ← plotting, site build, external-run pinning, vault checks
configs/              ← YAML configs for exp6 and the phase-diagram sweep
checklists/           ← reproducibility checklist
07_capstone/          ← capstone plan, execution log, writeup, notes
```

## Conventions that bite

- **Everything runs from the repo root.** `FIGURES_DIR`, `RESULTS_DIR`, `CHECKPOINTS_DIR` are CWD-relative (`Path("figures")`, `Path("results")`, …). Run experiments as `uv run python -m src.experiments.expN_*` from the root.
- **`scripts/` is first-class and is linted.** It exports no package; tests import it as an implicit namespace package.
- **This is not a distributable package.** `pyproject.toml` has no `[build-system]`; the code is used in-place via `uv run`.
- **Never push to `main`.** Work on `dev`, merge by PR with CI green.

## Open decisions

Current status lives in `portfolio/RESULTS.md` (per-rung table) and `portfolio/LEDGER.md` (audits and retractions).
Do not re-derive status from the ADR ledgers (0001–0030 are historical and closed,
see `docs/adr/0031-closure.md`; they live in `archive/process/adr/`).

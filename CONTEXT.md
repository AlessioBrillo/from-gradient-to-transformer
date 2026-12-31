# CONTEXT — From Gradient to Transformer to Circuit

Single-context domain map for this repo. Read this before touching `src/`, the
capstone, or any portfolio number. Vocabulary here is canonical: use these terms,
not synonyms.

## What this repo is

A mechanistic-interpretability research codebase with a learning vault beside it. The thesis:
**interpretability measurements go wrong in a few recurring ways, and small models let you catch them**.
Every public number traces to a committed run manifest.

## Vocabulary

| Term | Meaning here |
|---|---|
| **Rung** | One experiment on the capstone ladder (1–7; ACDC, the original Rung 6, descoped 2026-08-01; Rung 6 is now attribution patching). Lives in `src/experiments/expN_*.py`. |
| **Manifest** | `results/<experiment>.json` written by `src/results.py::ResultsManifest`. Carries seeds, args, per-seed metrics, aggregate (mean/std/min/max/n), wall clock, git SHA + dirty flag, device, param count. |
| **Ledger** | `portfolio/LEDGER.md` (summary and index) and `portfolio/LEDGER-ENTRIES.md` (the entries) — the Honesty Ledger. Audit findings, retractions, and pending items. The authority on what is true. |
| **Claim** | Any public number. A claim is *backed* only if a `<!-- manifest: ... -->` tag in a tracked document resolves to a tracked, non-empty manifest. `make verify-claims` enforces this. |
| **verify-claims** | `python -m src.results verify`. Enforces: tag resolves, manifest seeded, aggregate non-empty, figures exist and are tracked, every manifest is cited. It does **not** parse prose numbers; `scripts/docs_audit.py` checks the sentences around the tags against a pinned list of retracted claims. |
| **Quick / Standard scale** | `--quick` is a smoke config (minutes, CPU). `--standard` is the canonical config recorded in the Makefile — the single source of truth for "standard scale". |
| **Grokking (REPRODUCED)** | A run reaching val accuracy ~1.0 with a **sparse** Fourier embedding (the Nanda et al. circuit). The Rung 2 verdict since 2026-10-14, measured by the energy metric. The 2026-08-11 NO-GROK label was an L1-metric artifact — retracted; see the Honesty Ledger. |
| **energy_sparse** | The sparsity criterion: 90% of the embedding *energy* sits in fewer than a quarter of the folded frequencies (fewer than 14 of 56 at P = 113). It replaces the L1-mass k99, which calls noisy sparse embeddings dense. Until 2026-12-23 this file gave the rule as "< P/2", which would pass everything. |
| **Induction head** | An attention head attending from the current query `q` to the token **after the previous occurrence of the current token** — on this repo's `prefix + prefix` task, the key `q-(L-1)`. Detected by the shared detector (`src/experiments/induction_detection.py`): induction mass ≥ 0.3 **and** a K-composition score ≥ 0.4 with an earlier layer. The previous "diag+1" detector measured `q-1` (the previous token) and the "0/8" counts it produced were retracted on 2026-10-19 — see the Honesty Ledger. |
| **Prefix-copying head** | What the standard-scale run actually found (2026-10-20): 3 heads per seed with a copy-offset mass of 0.81, all in the first layer, K-composition 0.08 — and the dissociation probe puts the copy on the **fixed offset**, not on the previous occurrence of the same token. On a perfectly periodic task the two are the same function in-distribution; only the probe (a second half that is a permuted copy of the prefix) can tell them apart, and it says the copy is positional. |
| **Variable-distance task** | The content-based task of ADR-0033: a key of distinct tokens, verbatim copy blocks whose source windows and positions are resampled per sequence, so the distance between a token and its previous occurrence changes from block to block. The best single fixed offset explains 0.155–0.165 of its copy queries (measured on the run), so a fixed-offset head cannot solve it and the content hypothesis is testable. `src/experiments/induction_tasks.py`. Run on GPU 2026-11-09 and again 2026-11-17 after the seeding fix: the copy is content-based on 3/3 seeds (0.9968–0.9997 against the fixed-offset baseline), the per-head confirmation fires on 0/3 seeds (it fired on 1/3 before the fix), and the circuit differs between seeds (see **Relay**). |
| **Two verdicts** | The content task publishes **two** verdicts, never one: the **pre-registered** one (the training run alone — criterion 7 was not part of it) and the **causal addendum** (the same run plus the cascade that measures criterion 7, executed later, at another commit, and declared as such in the artifact's provenance). `src/experiments/content_verdict.py` at tag `v4.0.0`, schema `content-verdict/2`. |
| **Copy query** | A position `q` where "copy the token that followed the previous occurrence" is the right answer: `tokens[q+1] == tokens[prev(q)+1]`. Derived from the tokens alone, so the detector never has to trust the generator. |
| **Superposition** | More features than dimensions, represented as non-orthogonal directions. Rung 3 reproduces its phase transition (10/20 features represented when dense, 20/20 when sparse). |
| **k₉₀ / k₉₉** | Number of Fourier frequencies needed to hold 90% / 99% of the embedding energy. `k_99_percent` in old manifests is the retracted L1-mass variant. |
| **Relay** | A copy circuit (Rung 1b, ADR-0051): layer 1 writes a token and its successor into later positions, layer 2 matches (key) and reads (value) that copy. Found on two of three published seeds. |
| **Smallest sufficient set** | The label of a copy circuit (ADR-0052): the smallest set of layer 2's inputs (Q, K, V) through which layer 1's output is enough for copying. `KV` is a relay, `Q` a pointer, `K` the textbook composition. |
| **P** | Modulus of the modular-addition task (P=113 is the flagship scale). |

The manifests behind the terms above: **Induction head** and **Prefix-copying
head** <!-- manifest: results/induction_standard.json -->, **Variable-distance
task** <!-- manifest: results/induction_content.json -->, **Grokking**
<!-- manifest: results/grokking_nanda_p113.json -->.

## Rung → module map

Status is not repeated here: the generated table in `portfolio/RESULTS.md` is the source.

| Rung | Module |
|---|---|
| 1 Prefix-copying heads | `src/experiments/exp1_induction_heads.py` |
| 1b Copy circuits | `src/experiments/exp13_copy_channels.py` |
| 1b Circuit census (ADR-0052) | `src/experiments/exp14_circuit_census.py` |
| 1b What decides the circuit (ADR-0056 to ADR-0058) | `src/experiments/exp16_circuit_origin.py` |
| 1c Formation in Pythia-70m | `src/experiments/exp8_pythia_formation.py`, ablation in `exp9_pythia_ablation.py` |
| 2 Grokking (flagship) | `src/experiments/exp2_grokking.py`, `exp2_frequency.py`, `exp2_progress.py` |
| 3 Superposition | `src/experiments/exp3_superposition.py` |
| 4 Circuit patching | `src/experiments/exp4_circuit_patching.py` |
| 5 Sparse autoencoder | `src/experiments/exp5_sae_dashboard.py`, `exp5_fidelity.py`, `exp5_features.py`, `exp5_copied_token.py` |
| 6 Attribution patching | `src/experiments/exp10_gpt2_atp.py`, `exp11_gpt2_l9h6.py` |
| 7 GPT-2 small | `src/experiments/exp7_gpt2_small.py`, `exp12_selfrepair.py`, `exp15_repair_sources.py`, model in `src/models/gpt2.py` |
| Capstone | `src/experiments/exp6_capstone.py`, `exp6_memorization.py`, `exp6_frequency.py` |

Shared model: `src/models/decoder_only_transformer.py` (RMSNorm + RoPE + causal
multi-head attention + KV cache), used by `exp6` (capstone). Rung 1 uses
`src/models/attention_only_transformer.py`, Rung 2
`src/models/one_layer_transformer.py`, Rung 7 `src/models/gpt2.py`; Rungs 3 and
5 define their small autoencoders in their own experiment module.

## Repo map

```
CONTEXT.md            ← this file
docs/adr/             ← dated architecture/research decisions (0031 onward)
portfolio/LEDGER.md   ← Honesty Ledger: the authority on what is true; full text in LEDGER-ENTRIES.md
portfolio/RESULTS.md  ← per-rung status and numbers
src/results.py        ← manifests + verify-claims
src/paper_numbers.py  ← every measured number of the paper against its manifest
results/history/      ← records no current page rests on, still checked
src/experiments/      ← one module per rung
scripts/              ← plotting, site build, external-run pinning, vault checks
configs/              ← YAML config for exp6
vault/                ← study notes, exercises, proofs and the capstone plan (07_capstone)
```

## Conventions that bite

- **Everything runs from the repo root.** `FIGURES_DIR`, `RESULTS_DIR`, `CHECKPOINTS_DIR` are CWD-relative (`Path("figures")`, `Path("results")`, …). Run experiments as `uv run python -m src.experiments.expN_*` from the root.
- **`scripts/` is first-class and is linted.** It exports no package; tests import it as an implicit namespace package.
- **This is not a distributable package.** `pyproject.toml` has no `[build-system]`; the code is used in-place via `uv run`.
- **Never push to `main`.** Work on `dev`, merge by PR with CI green.

## Open decisions

Current status lives in `portfolio/RESULTS.md` (per-rung table) and `portfolio/LEDGER.md` (audits and retractions).
Do not re-derive status from the ADR ledgers (0001–0030 are historical and closed,
see `docs/adr/0031-closure.md`; they live in `archive/process/adr/` at tag `v3.5.0`).

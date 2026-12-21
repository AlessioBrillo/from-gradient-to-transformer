# From Gradient to Transformer to Circuit

<a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT"></a>
<a href=".woodpecker/ci.yml"><img src="https://img.shields.io/badge/CI%20gate-Woodpecker%20%28authoritative%29-lightgrey" alt="CI gate: Woodpecker (authoritative)"></a>
<a href="https://github.com/AlessioBrillo/from-gradient-to-transformer/actions/workflows/record-checks.yml"><img src="https://github.com/AlessioBrillo/from-gradient-to-transformer/actions/workflows/record-checks.yml/badge.svg" alt="Record checks mirror on GitHub Actions"></a>

I train small transformers from scratch and reverse-engineer the algorithms they
learn, with hand-written hooks, activation patching, path patching and sparse
autoencoders. Every public number in this repository traces to a committed run
manifest, and a CI gate fails when one does not.

![Grokking on modular addition: validation accuracy jumps long after training accuracy saturates](portfolio/figures/exp2_grokking_curve.png)

*A small transformer memorizes a modular-addition table for a long time before validation
accuracy jumps to near-perfect: the grokking transition, plotted from the committed run.
The periodic dips after convergence are in the logged curves themselves: training loss rises
in the same epochs, so this is a training wobble, not an evaluation artifact. Its cause was
not analysed; the final accuracy is unaffected.*

**Live site:** <https://alessiobrillo.github.io/from-gradient-to-transformer/> · [mini-paper (PDF)](https://alessiobrillo.github.io/from-gradient-to-transformer/paper.pdf) · [GPT-2 attention-head explorer](https://alessiobrillo.github.io/from-gradient-to-transformer/explorer/index.html) · [Releases](https://github.com/AlessioBrillo/from-gradient-to-transformer/releases)

## Start here

| If you are | Read | Time |
|---|---|---|
| Evaluating me for a role | [What this repository demonstrates](#what-this-repository-demonstrates): each skill mapped to what proves it | 2 minutes |
| Curious how it went | [The journey in one page](docs/journey.md): eleven turns that changed what the repository claims | 5 minutes |
| A researcher | [What is reproduced, what is not, and how to check a number](docs/for-researchers.md) | 5 minutes |
| Applying the method to your own repository | [Reusing the method](docs/for-researchers.md#reusing-the-method): manifests, tags, ratchets and a ledger | 10 minutes |
| Learning the subject | [The study path, phase by phase](docs/for-learners.md) | as long as you like |

## Results

The flagship is reproduced; the others are reported as measured, negatives
included. The full record, with every retraction, is the
[Honesty Ledger](portfolio/LEDGER.md).

![Research roadmap: seven rungs and a capstone with their recorded status](portfolio/figures/roadmap.svg)

<!-- status:begin -->

| Rung | Question | Verdict | Key result |
|---|---|---|---|
| [1 Prefix copying](portfolio/projects/rung-1-induction-heads/index.md) | Do copying heads form in a 2-layer attention-only model? | **Yes, fixed-offset** | 3 heads per seed; copy-offset mass 0.81 [0.76–0.91], ablation effect 0.59 [0.46–0.79], path-patch effect 0.71 [0.65–0.74]. The copy follows the **fixed offset**: prefix-copying heads, not induction heads. Fixed batches memorize (0.46% against 53.5% validation accuracy with fresh batches) |
| [1b Content-based copying](docs/adr/0033-content-based-induction-task.md) | Does the copy become content-based when the positional shortcut is removed? | **Both pre-registered verdicts NEGATIVE** | Behaviour: yes (copy accuracy 0.9986 [0.9968–0.9997] against a 0.159 [0.155–0.165] fixed-offset baseline). The circuit differs between seeds and the pre-registered per-head rule confirms **no** head |
| [1c Formation in Pythia-70m](portfolio/projects/rung-1-induction-heads/index.md) ([ADR-0037](docs/adr/0037-pythia-induction-formation.md)) | When does an induction head appear in training, and does it match by content? | **Both pre-registered verdicts pass** | Between steps 512 and 1000, and by content from the start. **Causally used**: mean-ablating that head removes 61% of the in-context gain at step 1000 and 13% at the end of training, above random heads (ADR-0039); one training run |
| [2 Grokking ★](portfolio/projects/rung-2-grokking/index.md) | Does the sparse Fourier circuit of Nanda et al. appear? | **Reproduced** | Validation accuracy 0.9999 [0.9997–1.0000], embedding energy in 5.7 [4.0–7.0] of 56 frequencies; 3/3 seeds sparse. The restricted-loss progress measure (ADR-0044) did not meet its pre-registered rule |
| [3 Superposition](portfolio/projects/rung-3-superposition/index.md) | How do features pack into fewer dimensions as sparsity changes? | **Phase transition reproduced** | 10/20 features represented when features are dense, 20/20 when they are sparse |
| [4 Circuit patching](portfolio/projects/rung-4-circuit-patching/index.md) | Can a circuit be validated causally, end to end? | **Yes, end to end** | On Rung 1's own checkpoint: head ablation 0.5895 [0.4638–0.7856], path patching 0.7052 [0.6479–0.7421] |
| [5 Sparse autoencoder](portfolio/projects/rung-5-sae/index.md) | Can a dictionary recover features from a real residual stream? | **Partly: sparse, but most features dead** | 3.7% of 512 features active, 66% never fire. Pre-registered sweep (ADR-0036): a 64-feature dictionary passes (19% dead), 128 and 256 fail (30%, 54%), with the same verdicts on three SAE seeds. On two other source models (ADR-0041) 64 passes on one and fails on the other; dead-feature resampling (ADR-0043) passes on all three. Loss recovered 0.999 [0.997–1.000] against 0.57 [0.34–0.83] for a PCA of the same size (ADR-0045) |
| [6 Attribution patching](portfolio/projects/rung-6-atp/index.md) | Does a one-pass first-order estimate rank GPT-2's heads like exact patching? | **Yes** (pre-registered, ADR-0040) | Spearman 0.964 [0.952–0.971] over 144 heads, 2 of 3 name movers in its top 10, at 2.3% of the cost. Not ACDC: no edges, no pruning; one model, one task |
| [7 GPT-2 small](portfolio/projects/rung-7-gpt2-small/index.md) | Do the same instruments work on a real pretrained model? | **Instruments validated; ablation did not reproduce** | Match the Hugging Face reference; the two literature induction heads rank 1 and 2 of 144. Under zero or mean ablation, 4 of 8 pre-registered stages failed (ADR-0034, ADR-0035). One-hop path patching ranks the three name movers first to third. A self-repair check (ADR-0046) failed as written: its statistic has the wrong sign |
| [Capstone: joint training](07_capstone/execution-log.md) | Does one decoder-only transformer learn both tasks at once? | **No: it memorizes modular addition and does not generalize** | After 20000 steps accuracy on the modular training equations is 1.00 and on held-out ones 0.17 [0.15–0.21]; induction accuracy is 0.5034 [0.5032–0.5036]. The same modular task alone groks (Rung 2); ADR-0047 |

<!-- manifest: results/grokking_progress_p113.json -->
<!-- manifest: results/gpt2_selfrepair.json -->
<!-- manifest: results/capstone_memorization.json -->
<!-- manifest: results/induction_standard.json -->
<!-- manifest: results/exp4_standard.json -->
<!-- manifest: results/exp1_induction_fixed_batches.json -->
<!-- manifest: results/exp1_induction_fresh_batches.json -->
<!-- manifest: results/induction_content.json -->
<!-- manifest: results/pythia_formation.json -->
<!-- manifest: results/pythia_ablation.json -->
<!-- manifest: results/grokking_nanda_p113.json -->
<!-- manifest: results/exp3_superposition_sweep.json -->
<!-- manifest: results/exp3_superposition.json -->
<!-- manifest: results/exp5_real_activations.json -->
<!-- manifest: results/exp5_sae_n64.json -->
<!-- manifest: results/exp5_sae_n128.json -->
<!-- manifest: results/exp5_sae_n256.json -->
<!-- manifest: results/sae_fidelity.json -->
<!-- manifest: results/gpt2_atp.json -->
<!-- manifest: results/gpt2_small_stage2.json -->
<!-- manifest: results/capstone_20k.json -->

<!-- status:end -->

The table is the short version. The per-rung detail, caveats and every stage are
in [portfolio/RESULTS.md](portfolio/RESULTS.md) and the
[rung index](portfolio/projects/README.md).

★ Flagship. Rung 6 as first planned (automated circuit discovery) was deleted on
2026-08-01: its placeholder simulated the comparison with random draws. What exists is
attribution patching, with a real run behind it; ACDC itself stays descoped.

## What this repository demonstrates

| Skill | Open this |
|---|---|
| Reproducing a published result | [Grokking with its sparse Fourier circuit](portfolio/projects/rung-2-grokking/index.md) |
| Causal interpretability written by hand | [Activation patching, ablation and path patching](src/experiments/exp4_circuit_patching.py), no interpretability library |
| Experiments that can fail | [GPT-2 small against rules fixed in advance](portfolio/projects/rung-7-gpt2-small/index.md), failed stages published |
| Catching a wrong instrument | [The detector that measured the wrong offset](docs/adr/0032-induction-detector-and-the-positional-shortcut.md) |
| A transformer from scratch | [RMSNorm, rotary embeddings, KV cache](src/models/decoder_only_transformer.py) |
| A record that checks itself | [`results.py`](src/results.py), [`docs_audit.py`](scripts/docs_audit.py), [the gate](.woodpecker/ci.yml) |
| Deciding and stopping | [ADRs](docs/adr/README.md), [the descope register](06_production_ai/notes/descope-register.md) |

What it does not demonstrate: scale (the trained models are small and their tasks synthetic;
the large models are pretrained ones, measured only) or teamwork (it is solo work).

## Why the record can be trusted

These claims have been through sixteen audits, and each one is written up in the
[Honesty Ledger](portfolio/LEDGER.md) with what was wrong and what changed.
They found numbers that were wrong or unbacked, a negative verdict that its own
metric had manufactured (the 2026-08-11 "no grokking" result, retracted on
2026-10-14), a published verdict the code could not reproduce, and a run seed
that did not pin the model's initial weights.

Two checks keep it that way, and both run in CI:

- `make verify-claims` fails if a claim tag has no committed manifest behind it;
- `make docs-audit` fails if the prose or a table around a tag contradicts the
  manifest, or if a retracted sentence comes back.

The mechanism does not depend on these experiments: see "Reusing the method" in
[docs/for-researchers.md](docs/for-researchers.md).

The merge gate is the [Woodpecker pipeline](.woodpecker/ci.yml): `ci-local` runs the
same steps locally and `make gate-status` posts a green local run as the `ci/local`
commit status. The `Record checks (mirror)` GitHub Actions workflow runs the record
checks for visibility on GitHub, and the Pages workflow deploys the site; neither is
the gate. The Woodpecker badge labels the gate; the Actions badge reports the mirror's
status and is not the gate.

## Essays

Five short pieces on how results here went wrong and how each was caught: [portfolio/essay](portfolio/essay/README.md).

## Quickstart

Requires Python 3.12, [uv](https://docs.astral.sh/uv/) and `make`. On Windows,
run the commands from Git Bash or WSL.

```bash
git clone https://github.com/AlessioBrillo/from-gradient-to-transformer
cd from-gradient-to-transformer
uv sync
make verify-claims     # 10 seconds: every public number against its committed manifest
make reproduce-quick   # smoke-test rungs 1 to 6 on CPU, about 20 to 30 minutes
make reproduce         # full-scale runs, hours; the GPU rungs are in docs/agents/gpu-runs.md
```

A single experiment runs as `uv run python -m src.experiments.exp2_grokking`.
Everything runs from the repository root.

## What is in the repository

| Path | Contents |
|------|----------|
| `src/experiments/` | One module per rung, each with a `--quick` and a full-scale mode |
| `src/models/` | The decoder-only transformer (RMSNorm, RoPE, KV cache) and the from-scratch models of the curriculum |
| `src/results.py`, `scripts/docs_audit.py` | Run manifests and the two record checks |
| `results/` | The tracked manifests: seeds, arguments, per-seed metrics, git SHA, device |
| `portfolio/` | The Honesty Ledger, the mini-paper (LaTeX), the model card, one page per rung |
| `notebooks/` | Kaggle/Colab notebooks for the GPU runs; see the [notebook index](notebooks/README.md) |
| `configs/` | YAML configs for the capstone and the phase-diagram sweeps |
| `references/` | Papers, books and courses the notes draw on |
| `docs/` | The [reader guides](docs/README.md) (hiring, researchers, learners), journey, audit kit and [ADRs](docs/adr/README.md) |
| `01_foundations/` … `07_capstone/` | The learning vault: notes, exercises and proofs for each phase |
| [`Dockerfile`](Dockerfile) | Reproduce the record without a local install: `docker build -t fgt .`, then `docker run --rm fgt` verifies claims or `docker run --rm fgt make reproduce-quick` runs the CPU smoke test |

The vault opens in [Obsidian](https://obsidian.md/) (`00_meta/00_home.md` is the
map). The domain vocabulary is in [`CONTEXT.md`](CONTEXT.md).

## The curriculum

| Phase | Folder | Theme |
|-------|--------|-------|
| 1 | `01_foundations/` | Linear algebra, calculus, probability, information theory, data tooling |
| 2 | `02_classical_ml/` | Regression, trees, SVM, PCA as the ancestor of sparse autoencoders |
| 3 | `03_deep_learning/` | Backpropagation from scratch, training dynamics, grokking |
| 4 | `04_nlp_and_transformers/` | Attention, QK/OV circuits, the residual stream, induction heads, patching |
| 5 | `05_llm_engineering/` | Model instrumentation: hooks, activation caching, deterministic inference |
| 6 | `06_production_ai/` | Reproducible research infrastructure: pinned environments, manifests, CI |
| 7 | `07_capstone/` | Train a decoder-only transformer and reverse-engineer it |

Per-skill status is in the [skill tree](00_meta/02_skill-tree.md). A skill is checked `[x]`
only when an exercise or proof written or co-written by the repository owner covers it
(`authorship: user` or `co`). Material drafted by an AI assistant stays `[~]` until then; the
open tasks are in [your turn](00_meta/07_your-turn.md). Items descoped with a dated
reason are listed in the [descope register](06_production_ai/notes/descope-register.md).

## How this was built

I designed the research programme and the pre-registrations, decided what to retract, and ran the
experiments. Claude Code (Anthropic's coding agent) wrote much of the code, tests and prose under
my direction; the record checks above exist because that makes unbacked claims easy to produce.
I can explain and defend what is written here. Exercises and proofs carry an `authorship` field
(`user`, `co` or `claude`); a skill counts as verified only with a solution I wrote or co-wrote,
see [the skill tree](00_meta/02_skill-tree.md) and [your turn](00_meta/07_your-turn.md).

## Questions and corrections

- Questions about the material: [GitHub Discussions, Q&A](https://github.com/AlessioBrillo/from-gradient-to-transformer/discussions/categories/q-a)
- Bugs, broken links or errata: [open an issue](https://github.com/AlessioBrillo/from-gradient-to-transformer/issues/new/choose)
- A number that does not reproduce: [CONTRIBUTING](.github/CONTRIBUTING.md) has the reporting checklist

## Contributing

Corrections, errata and independent reproductions are welcome: see
[CONTRIBUTING](.github/CONTRIBUTING.md), including the
[reproduction issue template](https://github.com/AlessioBrillo/from-gradient-to-transformer/issues/new?template=04_reproduction.yml).
The merge gate is the Woodpecker pipeline in `.woodpecker/ci.yml`, not GitHub
Actions.

## Citation and license

Cite with [`CITATION.cff`](CITATION.cff) (GitHub's "Cite this repository"
button). Notes and code are released under the MIT License (see `LICENSE`).
External resources remain with their respective authors.

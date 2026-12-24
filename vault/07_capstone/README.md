---
tags: [type/moc, phase/7, capstone, state/review]
---

# Capstone — Train + Reverse-Engineer

The capstone converges everything from Phases 1–6 into a single arc: **build a decoder-only transformer from scratch, then reverse-engineer the algorithms it learns.** This is the primary research vehicle for the MI thesis.

## Thesis (one sentence)

> I build a decoder-only transformer from scratch, then reverse-engineer the algorithms it learns — grokking modular addition with Fourier decomposition, induction heads, circuit verification via activation patching, and sparse autoencoder feature extraction.

## Experiment Ladder

Do in order; each produces a defensible standalone result:

### Rung 1 — Induction Heads (reliable fallback flagship)
Train a 2-layer attention-only transformer (~1–4 heads/layer) on repeated-random-token sequences. Identify induction heads by their characteristic attention pattern (\[A\]\[B\]…\[A\]→\[B\]). Verify causally via head ablation and logit-lens analysis.

- *Metric:* Per-token loss vs. context position; induction attention pattern; prefix-matching + copying decomposition; training-loss bump.
- *Compute:* Minutes to a couple hours on one GPU.
- *Reference:* Olsson et al., 2022; Connor Kissane's TransformerLens replication.

### Rung 2 — Grokking Modular Addition ★ (Primary Flagship)
Train a 1-layer transformer (d_model=128, 4 heads, d_mlp=512, ReLU) on a+b mod P (P=113). Observe delayed generalization (the grokking curve). Reverse-engineer the algorithm via Fourier decomposition of embeddings: the model learns a discrete Fourier transform and implements addition via trigonometric identities. Ablate individual Fourier frequencies to confirm.

- *Metric:* Train/test loss; Fourier weight sparsity; progress measures (memorization → circuit formation → cleanup).
- *Compute:* ~minutes/GPU per seed.
- *Reference:* Nanda et al., *Progress Measures for Grokking*, ICLR 2023 (oral).

### Rung 3 — Toy Models of Superposition
Train a tiny ReLU autoencoder on synthetic sparse features. Sweep sparsity to observe the phase change from monosemantic to superposed features. Plot feature geometry (pentagon/polygon polytopes).

- *Metric:* Feature recovery fraction; mean cosine similarity; phase-change sparsity threshold.
- *Compute:* CPU-minutes to GPU-seconds.
- *Reference:* Elhage et al., *Toy Models of Superposition*, 2022.

### Rung 4 — Circuit Verification via Activation Patching
Find and causally validate a circuit (IOI-style or task-specific) in GPT-2-small or the capstone model. Use activation patching / path patching to confirm each component's role. Evaluate faithfulness and minimality.

- *Metric:* Logit-difference recovery under patching; circuit faithfulness.
- *Compute:* Hours; GPT-2-small inference is cheap.
- *Reference:* Wang et al., *IOI Circuit*, ICLR 2023.

### Rung 5 — Sparse Autoencoder on Residual Stream
Train an SAE (start with ReLU baseline, then BatchTopK/JumpReLU) on activations from the capstone model's residual stream or MLP layer. Build a browsable feature dashboard via `sae-vis`. Report sparsity/reconstruction tradeoff.

- *Metric:* L0 vs. loss-recovered; dead feature rate; interpretability score.
- *Compute:* Moderate — activation harvesting + SAE training over hours to a day.
- *Reference:* Bricken et al., *Towards Monosemanticity*, 2023; Cunningham et al., ICLR 2024.

### Rung 6 — Attribution patching (ACDC, the original plan, descoped 2026-08-01)
Was meant to run ACDC (automated circuit discovery) on the Rung 4 task and compare the
recovered subgraph to the manual circuit. The placeholder implementation
(`exp6_automated_circuit.py`) simulated the comparison with `rng.poisson`/`rng.beta`/
`rng.exponential` draws plotted as if they were results, and was deleted rather than kept
as scaffolding.

Since 2026-12-11 Rung 6 is attribution patching, run for real and checked against exact activation patching on GPT-2 small (ADR-0040, `src/experiments/exp10_gpt2_atp.py`). ACDC itself stays descoped.

- *Reference:* Conmy et al., *ACDC*, NeurIPS 2023 (spotlight).

## Rules the plan kept

- **Distinctiveness gate.** Before publishing a rung, answer in one sentence "what did I add beyond the original?". A bare reproduction is table stakes: add an ablation or an extension, or do not headline it.
- **Methods have limits, and the record says so.** Reproductions under-replicate (grokking depends on weight decay, train fraction and seed; SAEs have dead features). Attribution patching is a linear approximation; activation patching can mislead through the LayerNorm denominator and subspace illusions (Makelov, Lange and Nanda 2023); circuit-faithfulness metrics are not robust (Heimersheim and Janiak 2024).
- **No safety overclaim.** This is the rigorous science of small models, not an alignment result.
- **One library per job, no dead dependencies.** Every notebook becomes a tested module or is deleted. The plan once named TransformerLens, SAELens and W&B; none is used (see the note at the top of `pyproject.toml`).

The original plan (ladder, timeline, flagship fallback, decision log) is `vault/07_capstone/research-plan.md` at tag `v3.6.0`.

## Pipeline

```
vault/07_capstone/
├── notes/          ← verdicts and design notes (the dated micro-phase sessions are at tag v3.5.0)
├── design.md       ← the joint-training pipeline and its honest limits
├── checklist.md    ← the phase gate and open items
├── writeup.md      ← what the capstone taught
└── execution-log.md ← what was actually run, with dates
```

**The capstone has no `src/`.** The model, the training loop, the Fourier
analysis and the SAE all live in the shared `src/` at the repository root —
`src/models/decoder_only_transformer.py`, `src/experiments/exp6_capstone.py` —
because the capstone's whole purpose is to exercise the *shared* stack that
Rungs 1–5 also use. A second, capstone-local copy would drift from the first, and
the two would disagree about what "the model" means.

An earlier version of this README showed a `vault/07_capstone/src/` tree with
`model.py`, `train.py`, `config.py`, `analysis.py` and `sae.py`. That tree was
never written; the directory held only a README describing it. Removed on
2026-10-11 rather than left as a promise (see `vault/06_production_ai/notes/descope-register`
for the same treatment applied to the rest of the unimplemented breadth).

Shared research code lives in `src/` at the repository root. Capstone-specific
*code* does not exist, by design; capstone-specific *content* is the notes and
the writeup.

## Architectural Decisions

| Component | Option | Selection | Where it is justified |
|-----------|--------|-----------|----------------------|
| Positional encoding | Sinusoidal / Learned / RoPE | RoPE | `vault/04_nlp_and_transformers/notes/positional-encoding-and-rope` |
| Normalization | Pre RMSNorm / Post LayerNorm | Pre RMSNorm | `vault/04_nlp_and_transformers/notes/decoder-only-architecture` |
| MLP activation | GELU / ReLU | ReLU (grokking standard) | `vault/02_classical_ml/notes/decision-trees` and the literature |
| Attention | MHA / MQA / GQA | MHA | `vault/04_nlp_and_transformers/notes/self-and-multi-head-attention` — each head independent, for interpretability |
| Weight decay | 0.1 / 1.0 / variable | 1.0 | critical for the grokking phase transition (Power et al., 2022) |

## Progress

- [x] Decoder-only transformer from scratch (`src/models/decoder_only_transformer.py`)
- [x] RMSNorm, RoPE, causal MHA, autoregressive generation
- [x] Hook points at every sublayer (27 cache entries per forward pass)
- [x] Tests for shape, gradient, causal mask, generation and cache
- [x] Pipeline runs end-to-end for at least one experiment (Rungs 1, 3, 4, 5 — see [[portfolio/RESULTS]])
  <!-- manifest: results/exp3_superposition.json -->
- [x] Grokking reproduction with progress measures and Fourier analysis (GPU, 3 seeds, both protocols)
  <!-- manifest: results/grokking_nanda_p113.json -->
- [x] At least one circuit verification (activation + path patching, `src/experiments/exp4_circuit_patching.py`, fixed 2026-08-01 — see [[vault/05_llm_engineering/proofs/intervention-validity]])
  <!-- manifest: results/exp4_standard.json -->
- [x] Rungs 1–5 completed; per-rung verdicts and numbers are in the generated table of [[portfolio/RESULTS]]
  <!-- manifest: results/induction_standard.json -->
  <!-- manifest: results/induction_content.json -->
  <!-- manifest: results/exp4_content.json -->
- [x] Mini-paper (LaTeX) written with abstract, method, results, ablations, limitations, references to primary literature — `portfolio/paper/main.tex`
  <!-- manifest: results/grokking_nanda_p113.json -->
- [x] Reproducibility harness: `uv sync && make reproduce` regenerates flagship figures
- [ ] One interactive artifact: SAE feature dashboard on HF Spaces (Rung 5) — **descoped 2026-10-11**: the dashboard is a browsable product, and the science it would show (a sparse dictionary on a 64-dimensional residual stream, 66% of its features dead) is already in the manifests.

## Datasets (synthetic, generated on-the-fly)

| Dataset | Purpose | Generation |
|---------|---------|------------|
| Modular addition pairs | Rung 2 (grokking) | All (a, b, (a+b) mod P) for P=113; split **by equation** — random (a, b) pairs held out, not whole target classes |
| Repeated random tokens | Rung 1 (induction heads) | Random sequences from vocabulary of size V; repeated tokens at controlled positions |
| Synthetic sparse features | Rung 3 (superposition) | Randomly active features with controlled sparsity; known ground-truth directions |
| IOI templates | Rung 4 (circuit patching) | Templated English sentences: "When [A] and [B] went to the store, [A] gave a book to" |

## Hardware

**Hardware.** The flagship runs are GPU runs: `results/grokking_nanda_p113.json`
(P=113, 3 seeds), `results/induction_standard.json` (Rung 1, 3 seeds) and
`results/capstone_20k.json` (3 seeds × 20k steps) all report `device: cuda`.
The Rungs 3/4/5 analyses and the phase-diagram sweep run on CPU by design, not
by necessity. Everything is reproducible on a laptop *except* the three GPU
manifests above; their notebooks are `notebooks/kaggle_*.ipynb` and their
provenance (git sha, seeds, device) is inside the manifest.

## Reference Resources

### Primary Literature (MI canon)
- Elhage et al., *A Mathematical Framework for Transformer Circuits* (Anthropic, 2021)
- Olsson, Elhage, Nanda et al., *In-context Learning and Induction Heads* (Anthropic, 2022)
- Nanda et al., *Progress Measures for Grokking via Mechanistic Interpretability* (ICLR 2023)
- Wang et al., *Interpretability in the Wild: a Circuit for IOI in GPT-2 small* (ICLR 2023)
- Elhage et al., *Toy Models of Superposition* (Anthropic, 2022)
- Bricken et al., *Towards Monosemanticity: Decomposing Language Models With Dictionary Learning* (Anthropic, 2023)
- Cunningham et al., *Sparse Autoencoders Find Highly Interpretable Features in Language Models* (ICLR 2024)
- Conmy et al., *Towards Automated Circuit Discovery for Mechanistic Interpretability* (NeurIPS 2023)

### Tooling
- TransformerLens (Nanda; maintained by Bryce Meyer)
- SAELens (Bloom, Tigges et al.)
- nnsight / NDIF (Fiotto-Kaufman et al.)
- sae-vis (McDougall & Bloom)
- Neuronpedia (Lin & Bloom)

### Architecture References
- Vaswani et al., *Attention Is All You Need* (NeurIPS 2017)
- Su et al., *RoFormer: RoPE* (2024)
- Karpathy — `nanoGPT`, `minGPT`; *Let's build GPT* (YouTube)
- Raschka — *Build a LLM From Scratch* (Manning)

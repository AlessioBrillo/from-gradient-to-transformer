---
tags: [type/moc, phase/7, capstone, state/review]
---

# Phase 7 · Capstone — MOC

Build a decoder-only transformer from scratch, then reverse-engineer what it learns. The result is the
[capstone page](../../portfolio/projects/capstone/index.md); the experiments it grew into are the
[rungs](../../portfolio/projects/README.md), with their status in [[portfolio/RESULTS]].

- [[vault/07_capstone/checklist|Capstone checklist]] — phase items and the stamped gate.
- [[docs/adr/0033-variable-distance-preregistration|Variable-distance task: pre-registration]] — the frozen task,
  thresholds and decision rule of Rung 1b.
- [[portfolio/LEDGER|Honesty Ledger]] — every correction.
- [Archived process history](https://github.com/AlessioBrillo/from-gradient-to-transformer/blob/v3.5.0/archive/process/README.md)
  and the longer capstone documents (plan, design, execution log), at tags `v3.5.0` and `v3.8.0`.

Rung 6 was first planned as automated circuit discovery (ACDC). Its placeholder drew random numbers and was deleted on
2026-08-01; it is now attribution patching.

## Rules the plan kept

- **Distinctiveness gate.** Before publishing a rung, answer in one sentence "what did I add beyond the original?". A bare reproduction is table stakes: add an ablation or an extension, or do not headline it.
- **Methods have limits, and the record says so.** Reproductions under-replicate (grokking depends on weight decay, train fraction and seed; SAEs have dead features). Attribution patching is a linear approximation; activation patching can mislead through the LayerNorm denominator and subspace illusions (Makelov, Lange and Nanda 2023); circuit-faithfulness metrics are not robust (Heimersheim and Janiak 2024).
- **No safety overclaim.** This is the rigorous science of small models, not an alignment result.
- **One library per job, no dead dependencies.** Every notebook becomes a tested module or is deleted. The plan once named TransformerLens, SAELens and W&B; none is used (see the note at the top of `pyproject.toml`).

## Architectural Decisions

| Component | Option | Selection | Where it is justified |
|-----------|--------|-----------|----------------------|
| Positional encoding | Sinusoidal / Learned / RoPE | RoPE | `vault/04_nlp_and_transformers/notes/positional-encoding-and-rope` |
| Normalization | Pre RMSNorm / Post LayerNorm | Pre RMSNorm | `vault/04_nlp_and_transformers/notes/decoder-only-architecture` |
| MLP activation | GELU / ReLU | ReLU (grokking standard) | `vault/02_classical_ml/notes/decision-trees` and the literature |
| Attention | MHA / MQA / GQA | MHA | `vault/04_nlp_and_transformers/notes/self-and-multi-head-attention` — each head independent, for interpretability |
| Weight decay | 0.1 / 1.0 / variable | 1.0 | critical for the grokking phase transition (Power et al., 2022) |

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

## Links

- ⬅️ [[vault/00_meta/00_home|Home]]

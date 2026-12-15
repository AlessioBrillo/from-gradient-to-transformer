---
tags: [portfolio]
---

# Portfolio

Research showcase for `from-gradient-to-transformer`: train small transformers from
scratch and reverse-engineer what they learn. Every public number is tied to a committed
run manifest by two checks (`make verify-claims`, `make docs-audit`). [RESULTS](RESULTS.md)
has the current status of every rung and the [Honesty Ledger](LEDGER.md) records every
retraction.

The flagship is **Rung 2: grokking modular addition**, reproduced on the Nanda protocol
(GPU, 3 seeds): validation accuracy 0.9999 ± 0.0002, with the sparse Fourier circuit
Nanda et al. describe. Negatives are published as measured: Rung 1b is NEGATIVE, Rung 5's
512-feature dictionary is mostly dead features, and four of the eight pre-registered
GPT-2 stages did not reproduce.

| Artifact | Link |
|----------|------|
| Headline results | [RESULTS](RESULTS.md) |
| Research plan | [research-plan](../07_capstone/research-plan.md) |
| Mini-paper | LaTeX source at [`paper/main.tex`](paper/main.tex); PDF compiled and shipped on the [live site](https://alessiobrillo.github.io/from-gradient-to-transformer/paper.pdf) (`make paper` compiles locally when a TeX toolchain is present) |
| Model card | [model-card](model-card.md) |
| GPT-2 attention-head explorer | [explorer](https://alessiobrillo.github.io/from-gradient-to-transformer/explorer/index.html) on the live site |
| Experiment tracking | descoped 2026-10-11: no W&B credentials; manifests on disk are the record |
| Code (experiments) | `src/experiments/` |
| Code (capstone model) | `src/models/decoder_only_transformer.py`; see [_MOC](../07_capstone/_MOC.md) |
| Real model (GPT-2 small) | [Rung 7](projects/rung-7-gpt2-small/index.md); pre-registered in [ADR-0034](../docs/adr/0034-gpt2-small-real-model-test.md) |
| Essays | [essay index](essay/README.md) |

The manifests behind the numbers above: Rung 2
<!-- manifest: results/grokking_nanda_p113.json -->, Rung 5
<!-- manifest: results/exp5_real_activations.json -->.

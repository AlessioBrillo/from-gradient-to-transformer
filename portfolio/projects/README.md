# Rung index

One page per rung: the question, the answer, the mistake worth knowing, the limits and how to rerun it. The
status table is in [RESULTS](../RESULTS.md); the corrections are in the [Honesty Ledger](../LEDGER.md).

**Start with these three.**

- [Rung 1: copying heads](rung-1-induction-heads/index.md), three circuits for one behaviour
- [Rung 2: grokking](rung-2-grokking/index.md), a sparse circuit that a metric called dense
- [Rung 7: GPT-2 small](rung-7-gpt2-small/index.md), why removing a head is a poor test

**Supporting results.**

- [Rung 3: superposition](rung-3-superposition/index.md)
- [Rung 4: circuit patching](rung-4-circuit-patching/index.md)
- [Rung 5: sparse autoencoder](rung-5-sae/index.md)
- [Rung 6: attribution patching](rung-6-atp/index.md)
- [Capstone: two tasks in one transformer](capstone/index.md)

## The models

Everything trained here is small and synthetic; no model trained here has seen natural language. The evidence is the
run records in `results/`. Weights are not distributed, except for three Rung 1b models that the notebook
[Break the instrument](../../notebooks/break_the_instrument.ipynb) opens.

| Where | Model | Parameters | Trained on |
|---|---|---|---|
| Rung 1, and read by Rungs 4 and 5 | Attention only, 2 layers of 4 heads, width 64, vocabulary 2048 | 299392 | Sequences whose second half repeats the first |
| Rung 1b | The same with vocabulary 256 | 70016 | Copy blocks at varying distances |
| Rung 2 | 1 layer of 4 heads, width 128, MLP 512 | 225792 | Addition modulo 113 |
| Rung 3 | ReLU autoencoder, 20 features into 5 dimensions | 120 | Synthetic sparse features |
| Rung 5 | Sparse dictionary, 64 to 512 features | 66112 at 512 | The residual stream of Rung 1 |
| Capstone | 4 layers of 8 heads, width 256, MLP 1024, RMSNorm and RoPE | 4259584 | Addition and copying together |
| Rung 1c | Pythia-70m, twenty public checkpoints | about 70 million | Not trained here |
| Rungs 6 and 7 | GPT-2 small, loaded into `src/models/gpt2.py` | 124,439,808 | Not trained here |

<!-- manifest: results/induction_standard.json -->
<!-- manifest: results/induction_content.json -->
<!-- manifest: results/grokking_nanda_p113.json -->
<!-- manifest: results/exp3_superposition.json -->
<!-- manifest: results/exp5_real_activations.json -->
<!-- manifest: results/capstone_20k.json -->
<!-- manifest: results/gpt2_small_stage2.json -->

Architecture decisions are indexed in [docs/adr/README.md](../../docs/adr/README.md).

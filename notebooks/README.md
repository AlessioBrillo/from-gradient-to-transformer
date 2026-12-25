# Notebooks

Kaggle and Colab notebooks for the GPU-gated runs. They share one contract (render, run, download,
pin, then cite the manifest) described in [docs/agents/gpu-runs.md](../docs/agents/gpu-runs.md).
The Kaggle notebooks are linted in CI by `tests/test_remote_notebooks.py`.

| Notebook | What it runs | Entry point |
|----------|--------------|-------------|
| [break_the_instrument.ipynb](break_the_instrument.ipynb) | **Start here.** Four measurements that were wrong, and the check that exposes each. Two minutes on a CPU, no training | [Open in Colab](https://colab.research.google.com/github/AlessioBrillo/from-gradient-to-transformer/blob/main/notebooks/break_the_instrument.ipynb), or `make reproduce-notebook` |
| [kaggle_grokking_p113.ipynb](kaggle_grokking_p113.ipynb) | Rung 2 audit on the Nanda-faithful protocol (positive control and protocol comparison) | `make remote-run-grokking GPU_USER=<you>` |
| [kaggle_induction_standard.ipynb](kaggle_induction_standard.ipynb) | Rung 1/4/5 standard-scale induction run and the head-validation cascade | `make remote-run-induction GPU_USER=<you>` |
| [kaggle_induction_content.ipynb](kaggle_induction_content.ipynb) | Rung 1b content-based induction task and its causal addendum | `make remote-run-induction-content GPU_USER=<you>` |
| [kaggle_pythia_ablation.ipynb](kaggle_pythia_ablation.ipynb) | Rung 1c Pythia-70m induction-head ablation (ADR-0039) | `make remote-run-pythia-ablation GPU_USER=<you>` |
| [kaggle_capstone_20k.ipynb](kaggle_capstone_20k.ipynb) | Capstone three-seed training run with full instrumentation | `make remote-run-capstone GPU_USER=<you>` |
| [kaggle_capstone_decay.ipynb](kaggle_capstone_decay.ipynb) | Capstone: weight decay against interference, three arms (ADR-0050) | `make remote-run-capstone-decay GPU_USER=<you>` |
| [kaggle_capstone_joint.ipynb](kaggle_capstone_joint.ipynb) | Capstone: the joint arm of ADR-0050 with its weights, for ADR-0053 | `python -m src.experiments.exp6_frequency` on its output |
| [kaggle_circuit_census.ipynb](kaggle_circuit_census.ipynb) | Rung 1b: 60 models trained together, to count their circuits (ADR-0052) | `make measure-circuit-census` on its output |
| [colab_grokking_full_run.ipynb](colab_grokking_full_run.ipynb) | Self-contained Colab run of the grokking setup | [Open in Colab](https://colab.research.google.com/github/AlessioBrillo/from-gradient-to-transformer/blob/main/notebooks/colab_grokking_full_run.ipynb) |

Validate a notebook locally before pushing anything:

```bash
make remote-dry-grokking
make remote-dry-induction-content
make remote-dry-pythia-ablation
```

Every downloaded manifest is validated and pinned by `scripts/pin_remote_run.py` before it can
enter `results/`; the manifest index is [results/INDEX.md](../results/INDEX.md).

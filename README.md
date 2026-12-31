# From Gradient to Transformer to Circuit

<a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT"></a>
<a href="https://github.com/AlessioBrillo/from-gradient-to-transformer/actions/workflows/record-checks.yml"><img src="https://github.com/AlessioBrillo/from-gradient-to-transformer/actions/workflows/record-checks.yml/badge.svg" alt="Record checks mirror on GitHub Actions"></a>

**How interpretability measurements go wrong, and the tests that catch them.**

I train small transformers from scratch, work out the algorithms they learn, and then run the same
hand-written tools on GPT-2 and Pythia. The most useful thing I found is how often the tool was wrong
and the model was fine:

| The measurement said | What was wrong | What caught it |
|---|---|---|
| "No Fourier circuit" | The metric added up noise | [An input whose answer is known](portfolio/essay/the-metric-that-called-a-circuit-dense.md) |
| "No copying heads, ever" | The detector watched the wrong position, and its test planted the same mistake | [Tests written from the definition](portfolio/essay/a-test-that-encodes-the-bug.md) |
| "No circuit behind the copy" | The rule knew one mechanism; the models used others | [Cutting one input at a time](portfolio/projects/rung-1-induction-heads/index.md) |
| "These GPT-2 heads do not matter" | Later heads cover for the ones you remove | [Following the direct path](portfolio/projects/rung-7-gpt2-small/index.md) |
| "Same seed, same model" | The weights were drawn before the seed was set | [Running one command twice](portfolio/essay/what-a-seed-pins.md) |

![Validation accuracy on modular addition jumps long after training accuracy saturates](portfolio/figures/exp2_grokking_curve.png)

*Grokking: the model memorizes modular addition, then much later learns to do it. Try
[switching its frequencies off](https://alessiobrillo.github.io/from-gradient-to-transformer/explorer/grokking.html).*

## Three results

<!-- status:begin -->

| Rung | Question | Verdict | Key result |
|---|---|---|---|
| [1b Copying, no shortcut](portfolio/projects/rung-1-induction-heads/index.md) | Which circuit copies a token when the distance varies? | **No single one (PASS)** | Of 30 models that all copy, 57% relay the token through layer 1 and the rest do it otherwise; a rule written for one circuit finds it in 20%. The initial weights bias which one forms; 33% later drift, and 3% without weight decay; removing it once the circuit has formed shows no effect |
| [2 Grokking](portfolio/projects/rung-2-grokking/index.md) | Does the sparse Fourier circuit of Nanda et al. appear? | **Reproduced** | 5.7 of 56 frequencies hold 90% of the energy; alone they give 99.3% accuracy, and without them 1.3% |
| [7 GPT-2 small](portfolio/projects/rung-7-gpt2-small/index.md) | Do the instruments work on a real pretrained model? | **Yes; the 4 removal rules FAIL** | Removing the heads that matter barely shows, because later heads compensate: 86% of the name movers' direct effect is hidden |

*Brackets are the minimum and maximum over the seeds in the manifest (three unless stated), not confidence intervals.*

<!-- manifest: results/grokking_progress_p113.json -->
<!-- manifest: results/gpt2_selfrepair.json -->
<!-- manifest: results/gpt2_selfrepair_adr0048.json -->
<!-- manifest: results/capstone_memorization.json -->
<!-- manifest: results/capstone_wd10_joint.json -->
<!-- manifest: results/capstone_wd01_solo.json -->
<!-- manifest: results/sae_copied_token.json -->
<!-- manifest: results/circuit_census.json -->
<!-- manifest: results/circuit_origin.json -->
<!-- manifest: results/circuit_drift.json -->
<!-- manifest: results/circuit_settled.json -->
<!-- manifest: results/induction_standard.json -->
<!-- manifest: results/exp4_standard.json -->
<!-- manifest: results/pythia_ablation.json -->
<!-- manifest: results/grokking_nanda_p113.json -->
<!-- manifest: results/grokking_key_frequencies.json -->
<!-- manifest: results/exp3_superposition_sweep.json -->
<!-- manifest: results/exp3_superposition.json -->
<!-- manifest: results/sae_fidelity.json -->
<!-- manifest: results/exp5_real_activations.json -->
<!-- manifest: results/gpt2_atp.json -->
<!-- manifest: results/capstone_20k.json -->

<!-- status:end -->

All ten, failures included, are in [RESULTS](portfolio/RESULTS.md).

## Check it yourself

Every published number points to a committed run record, and the build fails when a table disagrees with
its record. Prose is still checked by people, and that is where mistakes survive: every one found is
written up in the [Honesty Ledger](portfolio/LEDGER.md).

```bash
git clone https://github.com/AlessioBrillo/from-gradient-to-transformer
cd from-gradient-to-transformer
uv sync                # Python 3.12 and uv; on Windows use Git Bash or WSL
make verify-claims     # under a minute: every number against its record
make reproduce-quick   # 20 to 30 minutes on CPU: a small version of the trained experiments
```

## Where to go next

- **Five minutes:** [five times the measurement was wrong](portfolio/essay/five-times-the-measurement-was-wrong.md), or the
  [paper (PDF)](https://alessiobrillo.github.io/from-gradient-to-transformer/paper.pdf).
- **To play with the first result:** [cut the wires of thirty trained models](https://alessiobrillo.github.io/from-gradient-to-transformer/explorer/census.html) and see which still copy.
- **To see the mistakes happen:** [Break the instrument](notebooks/break_the_instrument.ipynb), a notebook that runs in
  [Colab](https://colab.research.google.com/github/AlessioBrillo/from-gradient-to-transformer/blob/main/notebooks/break_the_instrument.ipynb)
  in a couple of minutes.
- **To reuse the method or dispute a number:** [for researchers](docs/for-researchers.md).
- **To learn the subject from linear algebra up:** [for learners](docs/for-learners.md), the notes, exercises and proofs.
- **To read the code:** [`src/experiments/`](src/experiments/), one module per question, and
  [`src/models/`](src/models/). The vocabulary is in [`CONTEXT.md`](CONTEXT.md).

## What this is not

The trained models are small and their tasks synthetic; the larger ones are only measured. It is solo work
and nobody outside has reproduced it yet. If you try, please
[open a report](https://github.com/AlessioBrillo/from-gradient-to-transformer/issues/new?template=04_reproduction.yml).

## How it was built

I designed the research and the pre-registrations, decided what to retract, and ran the experiments.
Claude Code (Anthropic's coding agent) wrote much of the code, tests and prose under my direction; the
checks exist because that makes unbacked claims easy to produce. In the study notes, every exercise carries an
`authorship` label, and [your turn](vault/00_meta/07_your-turn.md) lists those I still have
to solve myself.

[Contributing](.github/CONTRIBUTING.md) · [Cite](CITATION.cff) · MIT License. The merge gate is the
[Woodpecker pipeline](.woodpecker/ci.yml); the badge above is a mirror.

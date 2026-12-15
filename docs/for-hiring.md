# What this repository demonstrates

A two-minute map from skill to evidence. Every row points at something you can
open and check; nothing here asks to be taken on trust.

The project: train small transformers from scratch, reverse-engineer what they
learned, and keep a public record in which every number is backed by a committed
run manifest. It is one person's project, built with an AI coding agent
([how](#how-this-was-built)) on a local CPU and free Kaggle/Colab GPUs.

## In 60 seconds

Three things to open first:

1. **A published result, reproduced.** Grokking on modular addition with its sparse Fourier
   circuit, on three seeds of three: [Rung 2](../portfolio/projects/rung-2-grokking/index.md).
2. **A real model, tested against rules fixed in advance.** GPT-2 small: four of eight
   pre-registered stages failed, and all four are published next to the ones that passed:
   [Rung 7](../portfolio/projects/rung-7-gpt2-small/index.md).
3. **A record that checks itself.** CI fails when a public number has no committed run behind it,
   or when a retracted sentence comes back: [`results.py`](../src/results.py),
   [`docs_audit.py`](../scripts/docs_audit.py), [Honesty Ledger](../portfolio/LEDGER.md).

## Research engineering

| Skill | Evidence |
|---|---|
| Reproducing a published result | Grokking on modular addition, sparse Fourier circuit, 3/3 seeds: [`exp2_grokking.py`](../src/experiments/exp2_grokking.py), [Rung 2 page](../portfolio/projects/rung-2-grokking/index.md) |
| Causal interpretability methods, written by hand | Activation patching, head ablation and path patching without an interpretability library: [`exp4_circuit_patching.py`](../src/experiments/exp4_circuit_patching.py), [`copy_circuit.py`](../src/experiments/copy_circuit.py) |
| Designing an experiment that can fail | A pre-registered task, thresholds and decision rule, frozen before the GPU run: [pre-registration](../07_capstone/notes/variable-distance-induction-preregistration.md), [ADR-0033](adr/0033-content-based-induction-task.md) |
| Studying a real model's training history | Twenty Pythia-70m checkpoints, criteria committed before the code: an induction head appears between steps 512 and 1000 and removing that one head takes away 61% of the in-context gain (one training run): [ADR-0037](adr/0037-pythia-induction-formation.md), [ADR-0039](adr/0039-pythia-induction-head-ablation.md), [`exp8_pythia_formation.py`](../src/experiments/exp8_pythia_formation.py) |
| Validating a cheap method against the expensive one | Attribution patching scores all 144 heads of GPT-2 small from one backward pass and agrees with exact patching at Spearman 0.964, at 2.3% of the cost; the pass rule was frozen first: [ADR-0040](adr/0040-gpt2-attribution-patching.md), [`exp10_gpt2_atp.py`](../src/experiments/exp10_gpt2_atp.py) |
| Catching a wrong instrument | The detector measured the wrong attention offset, and the "0 of 8 heads" it produced was retracted: [ADR-0032](adr/0032-induction-detector-and-the-positional-shortcut.md) |
| Reporting negative and partial results | A verdict that changed from PARTIAL to NEGATIVE when the experiment was re-run after a bug fix, published with the numbers that explain it and the first run kept: [`content_verdict.py`](../src/experiments/content_verdict.py), [Honesty Ledger](../portfolio/LEDGER.md) |
| Retracting my own conclusions | Sixteen dated audits, each with what was wrong and what changed, including a "no grokking" verdict my own metric had manufactured: [Honesty Ledger](../portfolio/LEDGER.md) |
| Writing it up | A LaTeX mini-paper compiled in CI: [`main.tex`](../portfolio/paper/main.tex) |

## Software engineering

| Skill | Evidence |
|---|---|
| A transformer from scratch | Decoder-only model with RMSNorm, rotary embeddings and a KV cache: [`decoder_only_transformer.py`](../src/models/decoder_only_transformer.py) |
| Fundamentals without a framework | Reverse-mode autodiff, PCA, decision trees and a BPE tokenizer, each with tests: [`micrograd.py`](../src/training/micrograd.py), [`src/models/`](../src/models/) |
| Testing | More than 800 test functions, including tests that plant a known mechanism and require the detector to find it: [`tests/`](../tests/), [`test_planted_induction_detector.py`](../tests/test_planted_induction_detector.py) |
| A CI gate that means something | One pipeline, runnable locally, covering lint, `mypy --strict` over all of `src/`, tests with a coverage floor, and the two record checks: [`.woodpecker/ci.yml`](../.woodpecker/ci.yml) |
| Long runs that survive interruption | Checkpoint, resume and per-seed recovery manifests: [`checkpointing.py`](../src/experiments/checkpointing.py), [`merge_manifests.py`](../src/experiments/merge_manifests.py) |
| Remote compute on a zero budget | A driver that renders a notebook, runs it on Kaggle, downloads the manifests and validates them before they enter the record: [`kaggle_run.py`](../scripts/kaggle_run.py), [`pin_remote_run.py`](../scripts/pin_remote_run.py), [GPU runs](agents/gpu-runs.md) |
| Reproducibility | Pinned environment (`uv.lock`), seeded runs, and a clean-clone proof: [proof](../06_production_ai/proofs/reproducible-from-clean-clone.md), [`clean_clone_check.sh`](../scripts/clean_clone_check.sh) |

## Architecture and judgement

| Skill | Evidence |
|---|---|
| Turning a principle into a mechanism | "No public number without evidence" is a program, not a guideline: manifests carry seeds, arguments, git SHA and device, and CI fails on an unbacked claim: [`results.py`](../src/results.py) |
| A self-auditing record | `src/results.py` (`make verify-claims`) and `scripts/docs_audit.py` (`make docs-audit`), with their own tests: any public number needs a committed manifest, and a retracted sentence cannot come back |
| Guarding against regression of the record | A ratchet of retracted sentences that must never reappear, and a check of table numbers against the manifests they cite: [`docs_audit.py`](../scripts/docs_audit.py) |
| Recording decisions with their alternatives | [ADRs](adr/README.md), and a [descope register](../06_production_ai/notes/descope-register.md) that gives a dated reason for everything deliberately not built |
| Stopping a process that stopped paying | The planning method used for two months was closed when it cost more than it returned: [ADR-0031](adr/0031-closure.md) |
| Removing dependencies | Seven libraries dropped because nothing imported them; the reasoning is in the comments of [`pyproject.toml`](../pyproject.toml) |

## How this was built

I built this repository with Claude Code, an AI coding agent, and I say so because a reader
can check it. I directed the work and approved each plan; most of the code, the tests and the CI
wiring was written by the agent and checked against the gate. The commit history cannot
tell the two apart (every commit is under my account), which is why the `authorship` field exists.

Who typed a line and who understands it are different questions. I know what is written in this
repository in detail, and I can explain, derive and defend any of it: pick any number, proof or
design decision and ask me. The `authorship` labels answer only the first question.

Exercises and proofs carry an `authorship` field: `user` (written by me), `co` (written
together) or `claude` (written by the agent). Today nine are marked `claude`; the rest are
unlabelled until I confirm each one by hand, and the vault check will make the field mandatory
once I have. The nine `claude` files are reference solutions, and
[the your-turn page](../00_meta/07_your-turn.md) lists them. The rule, in one place
([skill tree](../00_meta/02_skill-tree.md)): a skill is counted as verified only when a solution I
wrote or co-wrote exists next to the reference, so skills covered only by `claude` files stay `[~]`.

## What it does not demonstrate

Stated plainly, because the rest of the repository is:

- **Scale.** The models trained here have at most about 4.3 million parameters
  and every training task is synthetic. The real language models are
  pretrained ones, measured and not trained here: GPT-2 small (124M parameters; its
  ablation stages did not reproduce, one-hop path patching did) and the checkpoints
  of Pythia-70m (attention, loss and the ablation of one head).
- **Teamwork.** This is solo work. The review discipline is real (pull requests,
  a gate, written audits), but the reviewer was me.
- **Open results.** Three rungs are not clean wins: the content-based copying
  verdict (Rung 1b) is NEGATIVE, the GPT-2 small run (Rung 7) failed four of its
  eight pre-registered stages, and the sparse autoencoder's dictionary is mostly
  dead features at its original width of 512. A 64-feature dictionary passes the
  pre-registered rule on all three source models once dead features are resampled
  (ADR-0043); without resampling its verdict depended on the source model
  (ADR-0041). All are in the [Honesty Ledger](../portfolio/LEDGER.md).

## Where to look next

- The results at a glance: [README](../README.md#results)
- How it went, turn by turn: [the journey in one page](journey.md)
- The full record: [Honesty Ledger](../portfolio/LEDGER.md)
- How to verify a number yourself: [for researchers](for-researchers.md)

## Contact

- GitHub profile: [AlessioBrillo](https://github.com/AlessioBrillo)
- Questions and corrections: [GitHub Discussions, Q&A](https://github.com/AlessioBrillo/from-gradient-to-transformer/discussions/categories/q-a)
- Bugs, broken links or a number that does not reproduce: [Issues](https://github.com/AlessioBrillo/from-gradient-to-transformer/issues/new/choose)

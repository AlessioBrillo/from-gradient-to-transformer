# Rung index

One project page per rung: the question, the method, the key result, the reproduce command,
the limitations and the manifest behind it. The current numbers and every retraction are in
[RESULTS](../RESULTS.md); the dated audit trail is the [Honesty Ledger](../LEDGER.md).

| Rung | Project page | ADR / protocol | Status in one line |
|------|--------------|----------------|--------------------|
| 1 Prefix copying | [Rung 1](rung-1-induction-heads/index.md) | [ADR-0032](../../docs/adr/0032-induction-detector-and-the-positional-shortcut.md) | Heads form, but the copy follows a fixed offset: a prefix-copying circuit, not two-step induction |
| 1b Content-based copying | [Rung 1](rung-1-induction-heads/index.md) | [ADR-0033](../../docs/adr/0033-content-based-induction-task.md) | Behaviour is content-based; both pre-registered verdicts are NEGATIVE because no head passes the per-head rule |
| 1c Formation in Pythia-70m | [Rung 1](rung-1-induction-heads/index.md) | [ADR-0037](../../docs/adr/0037-pythia-induction-formation.md) | Both verdicts pass; the head is causally used ([ADR-0039](../../docs/adr/0039-pythia-induction-head-ablation.md)) |
| 2 Grokking | [Rung 2](rung-2-grokking/index.md) | Nanda et al. protocol | Reproduced: validation accuracy rises with a sparse Fourier circuit |
| 3 Superposition | [Rung 3](rung-3-superposition/index.md) | Pentagon geometry | Phase transition reproduced |
| 4 Circuit patching | [Rung 4](rung-4-circuit-patching/index.md) | Activation and path patching | End-to-end cascade on Rung 1's own checkpoint |
| 5 Sparse autoencoder | [Rung 5](rung-5-sae/index.md) | [ADR-0036](../../docs/adr/0036-sae-dictionary-size-sweep.md), [ADR-0038](../../docs/adr/0038-sae-sweep-seeds.md), [ADR-0041](../../docs/adr/0041-sae-sweep-checkpoints.md), [ADR-0043](../../docs/adr/0043-sae-dead-feature-resampling.md) | Sparse on real activations, but most features are dead; dictionary size matters |
| 6 Attribution patching | [Rung 6](rung-6-atp/index.md) | [ADR-0040](../../docs/adr/0040-gpt2-attribution-patching.md), [ADR-0042](../../docs/adr/0042-gpt2-l9h6-direct-vs-indirect.md) | Pass: the estimate ranks GPT-2's heads like exact patching |
| 7 GPT-2 small | [Rung 7](rung-7-gpt2-small/index.md) | [ADR-0034](../../docs/adr/0034-gpt2-small-real-model-test.md), [ADR-0035](../../docs/adr/0035-gpt2-mean-ablation-and-direct-path-patching.md) | Instruments validated; ablation stages did not reproduce; one-hop path patching did |

Architecture decisions are indexed in [docs/adr/README.md](../../docs/adr/README.md). The
roadmap figure is in the repository at `portfolio/figures/roadmap.svg`.

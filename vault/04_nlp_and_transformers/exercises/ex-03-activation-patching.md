---
tags: [type/exercise, phase/4, state/review]
authorship: user
---

# Exercise 03 — Activation Patching for Causal Circuit Verification

## Objective
Implement activation patching — a standard causal intervention in mechanistic interpretability. Replace activations at a specific (layer, position) with counterfactual values and measure the change in the model's output. It tests whether a component matters for a behaviour, instead of guessing from a pattern.

## Background
Activation patching (also known as "causal tracing" or "interchange interventions") swaps an activation of one run for the
same activation of another. There are two directions, and they answer different questions:

- **Denoising**: run the corrupted input, put one *clean* activation back. If the answer returns, that activation is *enough*
  to restore it.
- **Noising**: run the clean input, put one *corrupted* activation in. If the answer is lost, the clean value was *needed*.

Both need two inputs with known and different answers, and a metric that reads those two answers: the logit difference
between them.

## Implementation

This code runs as shown, on an untrained model: it shows the mechanics, not a circuit.

```python
import torch
from src.models.decoder_only_transformer import DecoderOnlyTransformer

torch.manual_seed(0)
model = DecoderOnlyTransformer(vocab_size=50, d_model=32, n_layers=2, n_heads=2).eval()
clean, corrupted = torch.randint(0, 50, (2, 1, 10))
answer, wrong = 7, 11  # in a real task: the right next token of each input

def logit_diff(logits):
    return (logits[0, -1, answer] - logits[0, -1, wrong]).item()

@torch.no_grad()
def denoise(layer, position):
    """Corrupted run with the clean residual stream after `layer`, at one position."""
    def hook(module, args, output):
        x, kv = output
        x = x.clone()
        x[:, position] = clean_cache[f"blocks.{layer}.resid_post"][:, position]
        return x, kv
    handle = model.blocks[layer].register_forward_hook(hook)
    try:
        patched = logit_diff(model(corrupted)[0])
    finally:
        handle.remove()
    return (patched - low) / (high - low)  # 0: nothing restored, 1: everything

with torch.no_grad():
    clean_logits, clean_cache = model(clean, return_cache=True)
    corrupted_logits, _ = model(corrupted)
high, low = logit_diff(clean_logits), logit_diff(corrupted_logits)
heatmap = torch.tensor([[denoise(layer, p) for p in range(10)] for layer in range(2)])
print(heatmap.round(decimals=2))

# Known answer: after the last block only the last position reaches the last logits.
assert torch.allclose(heatmap[1], torch.eye(10)[-1], atol=1e-4)
```

## Task: IOI Circuit Verification
Test the activation patching on an Indirect Object Identification (IOI) task, on GPT-2 small:

**Template**: "When [A] and [B] went to the store, [A] gave a book to" → answer: "[B]"

- **Clean input**: the sentence above
- **Corrupted input**: the same sentence with the second [A] replaced by [B], so the right answer becomes [A]

What Wang et al. (2023) report:
- **Duplicate-token heads** (early layers) act at the second occurrence of A, and notice that it is a repeat
- **S-inhibition heads** (middle) write at the final position and turn the name movers away from A
- **Name-mover heads** (late) act at the final position, attend to B and copy it

## Deliverables
- Patching heatmap (layer × position) for the IOI task
- Top-5 most important (layer, position) pairs with recovery values
- One-sentence interpretation of the circuit: "The model uses heads at layers X-X for duplicate-token detection, Y for S-inhibition, and Z for name-moving"

## Solution

`run_activation_patching` in `src/experiments/exp4_circuit_patching.py` does the noising direction on `resid_mid`, through a
hook on the attention module; `run_head_ablation` and `run_path_patching_to_logits` are the next two steps. What they found on
the Rung 1 model is on the [Rung 4 page](../../../portfolio/projects/rung-4-circuit-patching/index.md), and the
indirect-object task on GPT-2 small on the [Rung 7 page](../../../portfolio/projects/rung-7-gpt2-small/index.md).

> **Corrected 2026-12-27.** This page mixed the two directions, called hooks that this model does not have, and gave a table of
> recoveries (0.787, 0.270) from a patch retracted on 2026-08-01: it acted on the input of the MLP and never reached the residual
> stream ([why](../../05_llm_engineering/proofs/intervention-validity.md)). The code above was rewritten with an AI assistant and
> is executed as shown.

## Reference
- Wang et al., "Interpretability in the Wild: a Circuit for IOI in GPT-2 small," ICLR 2023
- Nanda's TransformerLens demo: activation patching notebook
- Zhang & Nanda, "Towards Best Practices of Activation Patching in Language Models: Metrics and Methods," ICLR 2024

## Links

- [[vault/04_nlp_and_transformers/notes/activation-patching]] — the theory note on activation patching that this exercise implements in code.
- [[vault/04_nlp_and_transformers/notes/path-patching]] — path patching extends single-node patching to edge-level interventions; the natural next step after mastering this exercise.

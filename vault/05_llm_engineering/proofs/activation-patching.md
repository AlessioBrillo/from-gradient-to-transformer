---
tags: [type/proof, phase/5, state/review]
created: 2026-07-08
authorship: user
---

# Proof to myself: Activation Patching Localizes Model Behavior

**Rule:** reconstructed without looking at notes.

## What I needed to demonstrate
Replacing a specific layer's activations from one forward pass with activations from another pass (with different input) changes the output in a way that localizes which layer encodes which information.

## What I produced from memory

```python
import torch
from src.models.decoder_only_transformer import DecoderOnlyTransformer

torch.manual_seed(0)
model = DecoderOnlyTransformer(vocab_size=50, d_model=32, n_layers=2, n_heads=2).eval()
x_a, x_b = torch.randint(0, 50, (2, 1, 8))

@torch.no_grad()
def run_a_with_b(layer, positions):
    """Prompt A, with the residual stream after `layer` taken from B at some positions."""
    def hook(module, args, output):
        x, kv = output  # a block returns (stream, key-value cache)
        x = x.clone()
        x[:, positions] = cache_b[f"blocks.{layer}.resid_post"][:, positions]
        return x, kv
    handle = model.blocks[layer].register_forward_hook(hook)
    try:
        return model(x_a)[0][:, -1]
    finally:
        handle.remove()

with torch.no_grad():
    a = model(x_a)[0][:, -1]
    logits_b, cache_b = model(x_b, return_cache=True)
b = logits_b[:, -1]

# Patching every position replaces all that later layers can see: it must give B exactly, at any
# layer. That checks the hook. It localizes nothing.
everything = slice(None)
assert torch.allclose(run_a_with_b(0, everything), b, atol=1e-5)
assert torch.allclose(run_a_with_b(1, everything), b, atol=1e-5)

# One position at a time does localize: how far does each move A's output towards B's?
for layer in range(2):
    moved = [1 - ((run_a_with_b(layer, [p]) - b).norm() / (a - b).norm()).item() for p in range(8)]
    print(f"after block {layer}:", [f"{m:.2f}" for m in moved])
```

After the last block only the last position matters, because the logits are read there. After block 0 the other positions can still
matter, through the attention of block 1. That difference between positions and layers is what patching localizes. The model
here is untrained, so the numbers say nothing about a behaviour.

> **Corrected 2026-12-27.** The first version replaced the whole stream after a block and read "the prediction became B's" as
> evidence that the block encodes the difference. It could not have failed: with every position replaced, the rest of the run *is*
> B's. The code was rewritten with an AI assistant.

## Outcome
- [x] Passed → check the skill in [[vault/00_meta/02_skill-tree]]
- [ ] Retry needed (what was missing): ...

## See also
- [[vault/05_llm_engineering/proofs/hook-intervention|Hook Intervention]] — the prerequisite: that a hook write into the residual stream is a valid causal intervention at all
- [[vault/04_nlp_and_transformers/notes/path-patching|Path Patching]] — the extension from "which layer matters" to "which edge between two heads matters"
- [[vault/05_llm_engineering/proofs/intervention-validity|Intervention Validity]] — the site / counterfactual / metric checks that decide whether a patch measures anything real

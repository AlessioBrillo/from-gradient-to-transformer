---
tags: [type/proof, phase/5, state/review]
created: 2026-07-08
authorship: user
---

# Proof to myself: Hook Intervention Changes Model Output

**Rule:** reconstructed without looking at notes.

## What I needed to demonstrate
That intervening on a specific layer's residual stream (via hooks) changes the model's output: the write path that every causal experiment here relies on.

## What I produced from memory

```python
import torch
from src.models.decoder_only_transformer import DecoderOnlyTransformer

torch.manual_seed(0)
model = DecoderOnlyTransformer(vocab_size=50, d_model=32, n_layers=2, n_heads=2).eval()
x = torch.randint(0, 50, (1, 8))

# Baseline: normal forward pass
logits_clean, cache_clean = model(x, return_cache=True)
pred_clean = logits_clean[:, -1, :].argmax(dim=-1)

# Intervention: zero out block 0's resid_post via a hook
def zero_out_hook(module, input, output):
    x, kv = output  # a block returns (stream, key-value cache)
    return torch.zeros_like(x), kv

handle = model.blocks[0].register_forward_hook(zero_out_hook)
logits_ablated, _ = model(x, return_cache=False)
handle.remove()
pred_ablated = logits_ablated[:, -1, :].argmax(dim=-1)

# Compare
changed = (pred_clean != pred_ablated).item()
print(f"Clean prediction: {pred_clean.item()}")
print(f"Ablated prediction: {pred_ablated.item()}")
print(f"Output changed: {changed}")
print(f"Largest logit change: {(logits_clean - logits_ablated).abs().max().item():.3f}")
```

The output changes, so the hook reaches the computation. That is all this shows. Zeroing the whole stream also erases the
embedding, and puts the later layers on an input they never see in training: a change may be an artefact of the zero and not a sign
of what the block does. A valid intervention also needs the right site, a sensible replacement value and the right metric
([[vault/05_llm_engineering/proofs/intervention-validity]]).

## Outcome
- [x] Passed → check the skill in [[vault/00_meta/02_skill-tree]]
- [ ] Retry needed (what was missing): ...

## See also
- [[vault/05_llm_engineering/notes/01-transformer-lens-hooks|TransformerLens Hooks]] — the lesson on `register_forward_hook` that supplies the write path this proof exercises
- [[vault/04_nlp_and_transformers/proofs/residual-stream-communication-channel|Residual Stream as a Communication Channel]] — why zeroing resid_post at block 0 propagates all the way to the final prediction
- [[vault/05_llm_engineering/proofs/activation-patching|Activation Patching]] — the same hook machinery used to swap activations between two runs instead of erasing them

---
tags: [type/proof, phase/5, state/review]
created: 2026-07-08
authorship: user
---

# Proof to myself: Determinism is Necessary for Reproducible Activation Analysis

**Rule:** reconstructed without looking at notes.

## What I needed to demonstrate
A forward pass gives different activations on the same input if it draws random numbers, and identical ones if it does not. An
analysis that compares two runs has to know which case it is in.

## What I produced from memory

```python
import torch
from src.models.decoder_only_transformer import DecoderOnlyTransformer

torch.manual_seed(0)
model = DecoderOnlyTransformer(vocab_size=50, d_model=32, n_layers=2, n_heads=2, dropout=0.1)
x = torch.randint(0, 50, (1, 8))

@torch.no_grad()
def largest_difference(seed=None):
    """Two runs of the same input; with `seed`, reseeded before each."""
    caches = []
    for _ in range(2):
        if seed is not None:
            torch.manual_seed(seed)
        caches.append(model(x, return_cache=True)[1])
    return max((caches[0][k] - caches[1][k]).abs().max().item() for k in caches[0])

model.train()
assert largest_difference() > 0          # dropout is on: the two runs differ
assert largest_difference(seed=42) == 0  # same seed, same dropout mask
model.eval()
assert largest_difference() == 0         # nothing random is left: no seed is needed
```

- For inference the switch that matters is `model.eval()`. The seed matters when something is drawn: dropout, sampling, data,
  initial weights.
- On a GPU some kernels are not deterministic even in this case. `torch.use_deterministic_algorithms(True)` asks for
  deterministic ones and raises an error where none exists. This proof ran on a CPU and does not test that.

> **Corrected 2026-12-27.** The first version compared a "non-deterministic" run with a seeded one, but the model had no
> dropout: both differences were 0, so it proved nothing. The code was rewritten with an AI assistant.

## Outcome
- [x] Passed → check the skill in [[vault/00_meta/02_skill-tree]]
- [ ] Retry needed (what was missing): ...

## See also
- [[vault/05_llm_engineering/notes/02-deterministic-inference|Deterministic Inference]] — the lesson whose seed / eval / deterministic-algorithm pipeline this proof reproduces
- [[vault/06_production_ai/notes/results-manifests-and-provenance|Results Manifests and Provenance]] — why bit-exact reruns are the precondition for trusting any recorded manifest
- [[vault/05_llm_engineering/exercises/ex-02-activation-harvesting|Activation Harvesting Exercise]] — the exercise that applies this determinism requirement to a real multi-prompt activation harvest

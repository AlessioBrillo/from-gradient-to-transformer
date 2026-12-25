---
tags: [type/lesson, phase/5, state/review]
state: review
created: 2026-07-08
---

# Deterministic Inference for Reproducible Research

## What it is
Deterministic inference means that the same model and input give identical activations every time **on the same hardware and library versions**. Across devices or versions expect small differences, not identity.

## Why it exists / what problem it solves
Some GPU kernels are non-deterministic, and dropout left on is random. Either means two nominally identical runs produce slightly different activations. For mechanistic interpretability this matters when an effect is as small as the noise; it also makes a real bug hard to tell from jitter. Deterministic inference fixes this by eliminating the sources of randomness.

## How it works

### Seed control
```python
import torch
import random
import numpy as np

def set_seed(seed: int = 42):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
```

### Deterministic algorithms
PyTorch offers `torch.use_deterministic_algorithms(True)` which forces every operation to use a deterministic implementation:

```python
torch.backends.cudnn.deterministic = True
torch.backends.cudnn.benchmark = False
torch.use_deterministic_algorithms(True)
# On CUDA also set CUBLAS_WORKSPACE_CONFIG=:4096:8 in the environment, before the first CUDA call.
```

**Seed before building the model.** A seed set after the constructor pins the data and not the weights: see
[what a seed pins](../../../portfolio/essay/what-a-seed-pins.md).

**Important caveat:** Some operations have no deterministic implementation (e.g., `torch.nn.functional.interpolate` on certain backends). Deterministic algorithms can also be slower (no cuDNN autotuning).

### Dropout at inference
Dropout must be disabled during harvesting — use `model.eval()` which disables dropout layers. Our `generate()` method already calls `self.eval()`.

### Float determinism
Floating-point non-associativity means `(a+b)+c != a+(b+c)`. Even with deterministic algorithms, different reduction orderings (e.g., attention softmax over variable-length sequences) can produce bit-level differences. For most MI work, tolerance-based comparison (`torch.allclose(atol=1e-5)`) is sufficient.

### Full pipeline
```python
def reproducible_forward(model, x, seed=42):
    set_seed(seed)
    model.eval()
    with torch.no_grad():
        logits, cache = model(x, return_cache=True)
    return logits, cache

r1 = reproducible_forward(model, x, seed=42)
r2 = reproducible_forward(model, x, seed=42)
assert all(torch.allclose(r1[1][k], r2[1][k]) for k in r1[1])
```

## Links
- [[vault/05_llm_engineering/notes/01-transformer-lens-hooks|TransformerLens Hooks]]
- [[vault/05_llm_engineering/notes/03-activation-harvesting|Activation Harvesting]]
- [[vault/04_nlp_and_transformers/proofs/residual-stream-communication-channel]]

## Open questions
- #question Does Apple MPS backend support deterministic algorithms in 2026?

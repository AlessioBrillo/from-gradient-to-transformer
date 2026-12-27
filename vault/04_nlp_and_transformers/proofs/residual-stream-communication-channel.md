---
tags: [type/proof, phase/4, state/review]
authorship: user
---

# Proof — The Residual Stream as a Communication Channel

The residual stream is the central highway of a transformer. Every layer reads from it and writes to it. Understanding this is essential for all MI work.

## The Architecture

A transformer block computes:
$$x_{mid} = x_{in} + Attention(Norm(x_{in})), \qquad x_{out} = x_{mid} + MLP(Norm(x_{mid}))$$

Each layer:
1. **Reads** from the residual stream ($x_{in}$)
2. **Computes** a delta ($\Delta_{attn} + \Delta_{mlp}$)
3. **Writes** the delta back to the same stream

This means the final representation before the unembed is:
$$x_{final} = x_{embed} + \sum_{l=0}^{L-1} (\Delta_{attn}^l + \Delta_{mlp}^l)$$

## Key Properties

### 1. Additive Updates
The residual stream is a running sum of all layer contributions. Each layer adds its output to the stream — nothing is overwritten. So the final stream is a plain **sum of contributions**, one per component. (Not a direct sum in the algebraic sense: the contributions overlap.)

### 2. Shared Vector Space
Every layer reads from and writes to the *same* $d_{model}$-dimensional space. This means:
- Different layers can communicate by writing to aligned directions
- A circuit can span multiple layers if they agree on the encoding
- The unembedding reads from this shared space to produce logits

### 3. Logit Lens
Because the residual stream is a shared vector space, we can project *any intermediate state* through the final norm and the unembedding to see the model's "partial predictions" at each layer:
$$\text{logits}_l = W_{unembed} \cdot \text{Norm}(x_{resid}^l)$$

This is the logit lens. It is a reading of intermediate states that were not trained to be read, not a record of reasoning.

### 4. Low-Rank Updates
Each attention head writes only into the column space of its $W_O$, which has dimension at most $d_{head}$. This limits how much information a single head can contribute.

## Code Verification

```python
import torch
from src.models.decoder_only_transformer import DecoderOnlyTransformer

torch.manual_seed(0)
model = DecoderOnlyTransformer(vocab_size=50, d_model=32, n_layers=3, n_heads=2).eval()
with torch.no_grad():
    _, cache = model(torch.randint(0, 50, (1, 8)), return_cache=True)

# The final stream is the embedding plus what every block wrote.
total = cache["hook_embed"].clone()
for i in range(3):
    total += cache[f"blocks.{i}.resid_mid"] - cache[f"blocks.{i}.resid_pre"]   # attention
    total += cache[f"blocks.{i}.resid_post"] - cache[f"blocks.{i}.resid_mid"]  # MLP
assert torch.allclose(total, cache["blocks.2.resid_post"], atol=1e-5)
```

## Connection to MI
- **Activation patching**: replace the residual stream at a specific (layer, position) with a counterfactual value and measure the effect. Because the stream is additive, the patch propagates forward to all downstream layers.
- **Circuit discovery**: a circuit is a subset of the computational graph that still produces the behaviour when all other edges are ablated. The residual stream's additivity makes this tractable.
- **TransformerLens caching**: `ActivationCache` stores residual stream states at every layer, enabling fast patching without re-running.

**I can explain the residual stream metaphor to a non-technical colleague: *"Think of the residual stream as a shared whiteboard. Each layer reads what's written, adds its own notes, and passes the whiteboard to the next layer."***

**I have reconstructed this analysis from memory without referring to notes.**

## Links

- [[vault/04_nlp_and_transformers/notes/qk-ov-circuits]] — the QK/OV circuits that write to and read from the residual stream, making the additive update concrete.
- [[vault/04_nlp_and_transformers/proofs/logit-lens]] — the logit lens technique that exploits the shared vector space to read partial predictions at every layer.

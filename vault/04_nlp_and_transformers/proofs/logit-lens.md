---
tags: [type/proof, phase/4, state/review]
authorship: user
---

# Proof — Logit Lens: Projecting Residual Stream to Vocabulary

## The Core Idea

The logit lens (nostalgebraist, 2020) is the simplest and most revealing tool in mechanistic interpretability: **project the residual stream at any layer through the unembedding matrix to see the model's partial predictions.**

Because the unembedding maps $d_{model}$-dimensional vectors to vocabulary logits:
$$\text{logits} = W_{unembed} \cdot \text{Norm}(x_{resid})$$

Any vector in the residual stream can be interpreted as the model's "best guess" at that point.

## Why It Works

The residual stream is additive:
$$x_{resid}^l = x_{embed} + \sum_{i=0}^{l} (\Delta_{attn}^i + \Delta_{mlp}^i)$$

Ignoring the final normalization, or freezing its scale, the unembedding is linear and the predicted logits at layer $l$ are:
$$\text{logits}^l = W_{unembed} \cdot x_{embed} + \sum_{i=0}^{l} W_{unembed} \cdot \Delta^i$$

Each term $W_{unembed} \cdot \Delta^i$ is the contribution of layer $i$ to the final prediction.

## Implementation

```python
import torch
from src.models.decoder_only_transformer import DecoderOnlyTransformer

@torch.no_grad()
def logit_lens(model, x):
    """Apply logit lens at every layer."""
    _, cache = model(x, return_cache=True)
    unembed = model.unembed.weight

    predictions = {}
    for key, value in cache.items():
        if "resid_pre" in key or "resid_post" in key:
            # value: (B, S, d_model), project last position
            logits = model.ln_final(value[:, -1, :]) @ unembed.T
            predictions[key] = logits

    return predictions
```

## What You Can See

### 1. Prediction Refinement
At early layers, the logit lens often predicts high-frequency tokens (common words, punctuation). As information flows through later layers, the prediction sharpens toward the correct answer. This reveals the model's "reasoning chain."

### 2. Attention Head Contributions
By zeroing a specific head's output and observing the logit lens change, you measure that head's contribution to the final prediction: compare `logit_lens(model, x)` before and after removing the head. The difference is a total effect: later layers have reacted to the
ablation. For the direct effect alone, project the head's own output.

### 3. Grokking Fourier Structure
For grokking on modular addition: applying the logit lens to the residual stream at each layer shows how the model gradually separates the correct answer's logit from the others. In the Fourier basis, the logit lens reveals which frequencies are being constructed at each layer.

### 4. Induction Head Copying
At position `i` where `token[i] == token[i - k]`, the logit lens at the second layer often shows increased probability for `token[i - k + 1]` — the induction head copying mechanism in action.

## Limitations
- The logit lens is a **linear projection** — it can miss information that requires multiple layers of nonlinear processing to decode
- LayerNorm scaling can distort the projection (mitigated by `fold_layer_norm` in TransformerLens)
- Zero ablation of attention is not a clean counterfactual (the model may compensate)

## Verification
```python
torch.manual_seed(0)
model = DecoderOnlyTransformer(vocab_size=50, d_model=32, n_layers=2, n_heads=2).eval()
test_input, correct_answer = torch.randint(0, 50, (1, 8)), 7  # use a trained model and its task
logits = logit_lens(model, test_input)

# How the correct answer's logit moves through the layers. It need not rise at every step:
# early layers can lower it, and intermediate streams are not trained to be read this way.
for key in logits:
    print(key, logits[key][0, correct_answer].item())
# The one exact check: the last residual stream must give the model's own logits.
assert torch.allclose(logits["blocks.1.resid_post"], model(test_input)[0][:, -1], atol=1e-5)
```

## Reference
- nostalgebraist, "interpreting GPT: the logit lens," LessWrong, 2020

**I have reconstructed this technique from memory without referring to notes.**

## Links

- [[vault/04_nlp_and_transformers/notes/qk-ov-circuits]] — the QK/OV circuits whose per-layer contributions the logit lens measures by projecting the residual stream through the unembedding.
- [[vault/04_nlp_and_transformers/proofs/residual-stream-communication-channel]] — the residual stream as a shared vector space is the foundation that makes the logit lens mathematically valid.

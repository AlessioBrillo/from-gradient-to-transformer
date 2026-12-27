---
tags: [type/exercise, phase/5, state/review]
skill: Model Instrumentation — synthetic circuit dataset construction
created: 2026-07-08
authorship: user
---

# Exercise: Synthetic Circuit Dataset Construction

## Goal / skill it demonstrates
Build two synthetic datasets (IOI-style and repeated prefix for induction heads), run our model on each, and compare attention patterns to show task-specific circuits.

```python
import torch
import itertools
from src.models.decoder_only_transformer import DecoderOnlyTransformer

def ioi_dataset(names, verbs, objects):
    """Generate IOI-style prompts: When {A} and {B} went..., {B} gave {obj} to [A]."""
    templates = []
    for A, B in itertools.permutations(names, 2):
        for verb in verbs:
            for obj in objects:
                templates.append({
                    "text": f"When {A} and {B} went to the store, {B} gave {obj} to",
                    "answer": A,
                    "subject": B,          # repeated: who gives
                    "indirect_object": A,  # named once: who receives, the answer
                })
    return templates

def repeated_prefix_dataset(prefixes):
    """Generate repeated prefix prompts for induction head detection."""
    templates = []
    for prefix in prefixes:
        templates.append({
            "text": f"{prefix} {prefix}",    # "the cat sat on the the cat sat on the"
            "prefix": prefix,
            "period": len(prefix) + 1,  # in characters, which are our tokens
        })
    return templates

model = DecoderOnlyTransformer(vocab_size=50, d_model=32, n_layers=2, n_heads=2)

# --- IOI Prompts ---
ioi_data = ioi_dataset(["Alice", "Bob"], ["went"], ["a book"])
print(f"Generated {len(ioi_data)} IOI templates")
print(f"  Example: '{ioi_data[0]['text']}' → answer: {ioi_data[0]['answer']}")

# Tokenize: use char-level mapping for our small model
char_to_idx = {c: i for i, c in enumerate("abcdefghijklmnopqrstuvwxyz ,.!?")}
def tokenize(text, max_len=64):
    ids = [char_to_idx.get(c, 0) for c in text.lower()[:max_len]]
    return torch.tensor([ids])

# Run IOI prompt and check attention
x = tokenize(ioi_data[0]["text"])
logits, cache = model(x, return_cache=True)
attn_probs = cache["blocks.0.attn.attn_probs"]
print(f"IOI attention shape: {tuple(attn_probs.shape)} (batch, n_heads, seq_len, seq_len)")

# --- Induction Head Prompts ---
ind_data = repeated_prefix_dataset(["the cat sat on the"])
print(f"\nGenerated {len(ind_data)} induction templates")
print(f"  Example: '{ind_data[0]['text']}'")

x_ind = tokenize(ind_data[0]["text"])
logits_ind, cache_ind = model(x_ind, return_cache=True)

# Attention from each query to the token after its previous occurrence, `period - 1` back.
# In a trained model a copying head has a high value here; this one is untrained.
attn_ind = cache_ind["blocks.0.attn.attn_probs"]
attn_ioi = attn_probs

offset = ind_data[0]["period"] - 1
for h in range(model.n_heads):
    on_ioi = attn_ioi[0, h].diagonal(-offset)[1:].mean().item()
    on_ind = attn_ind[0, h].diagonal(-offset)[1:].mean().item()
    print(f"  Head {h}: same offset on IOI={on_ioi:.3f}, on the repeated text={on_ind:.3f}")
```

## What I learned doing it
- Synthetic template design is the key bottleneck for circuit discovery — bad templates produce uninterpretable results.
- IOI requires the model to know name identity; with random weights the attention patterns show no meaningful structure. This is expected — circuit analysis only works *after* training.
- The repeated prefix dataset is the minimal setup for induction head detection.

## Linked skill
- [[vault/00_meta/02_skill-tree]] → Model Instrumentation: Synthetic dataset construction

## See also
- [[vault/05_llm_engineering/notes/04-circuit-datasets|Synthetic Dataset Construction for Circuit Tasks]] — the design principles (controlled templates, balanced confounders, clean baselines) behind these two datasets
- [[vault/04_nlp_and_transformers/notes/induction-heads|Induction Heads]] — the repeated-prefix dataset is exactly the probe that detects these heads
- [[vault/04_nlp_and_transformers/notes/activation-patching|Activation Patching]] — the causal test run on the IOI templates this exercise generates

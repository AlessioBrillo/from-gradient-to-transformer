---
tags: [type/exercise, phase/4, state/review]
authorship: user
---

# Exercise 02 — Detect Induction Heads by Attention Pattern

## Objective
Train a 2-layer attention-only transformer on repeated-token sequences, then identify induction heads by their characteristic attention pattern: `[A][B]...[A]` → attends to the position after the previous `[A]` to predict `[B]`. Confirm causally via head ablation.

## Background
Induction heads (Olsson, Elhage, Nanda et al., 2022) are a main mechanism behind in-context learning. An induction head at layer L performs:
1. **Prefix-matching**: attend to the previous occurrence of the current token (QK circuit)
2. **Copying**: copy the token that followed that previous occurrence (OV circuit)

The signature is attention from position `i` to position `i - (prefix_len - 1)`, the token after the previous occurrence, when the token at `i` matches the token at `i - prefix_len`.

## Implementation

### Step 1: Generate Repeated-Prefix Data
```
Sequence: [A₀, A₁, ..., Aₖ] [A₀, A₁, ..., Aₖ] ...
```
Half the sequence is a random prefix; the rest repeats it. For next-token prediction at the boundary, when A₀ reappears, the correct next token is A₁ — the induction head's job.

### Step 2: Train Attention-Only Transformer
```
2 layers, 4 heads/layer, d_model=64
AdamW, lr=1e-3, weight_decay=0.1
1000 epochs
```

### Step 3: Detect copying heads
For each head, average the attention on the copy source. With a prefix of length `L` that is `L - 1` places back:
```python
import torch

def copy_offset_mass(attn_probs, prefix_len):
    """Mean attention, per head, on the token after the previous occurrence. (B, H, S, S) -> (H,)"""
    offset = prefix_len - 1
    on_source = attn_probs.diagonal(offset=-offset, dim1=-2, dim2=-1)  # keys 0, 1, ... from query `offset`
    return on_source[..., 1:].mean(dim=(0, -1))  # the first query that repeats a token is prefix_len

# A planted head whose answer is known: every query looks `offset` places back.
S, L = 16, 8
planted = torch.zeros(1, 1, S, S)
for q in range(S):
    planted[0, 0, q, max(q - (L - 1), 0)] = 1.0
assert copy_offset_mass(planted, L).item() == 1.0
previous_token = torch.eye(S).roll(-1, 1)[None, None]
assert copy_offset_mass(previous_token.tril(), L).item() == 0.0
```
A head is a candidate if its mass is above 0.3. On a periodic sequence that is not enough to call it an induction head: a head
that always looks `L - 1` places back scores the same without reading a single token.

### Step 4: Causal Ablation
Remove each candidate head and measure the accuracy drop. The head has to be zeroed **before** `W_O`: after it the heads are
already mixed, and zeroing a slice of that output removes a piece of every head. `causal_ablation` in the experiment does it
with a `head_mask`.

## What came out
Measured on [Rung 1](../../../portfolio/projects/rung-1-induction-heads/index.md): three heads per seed, all in the **first**
layer and causally used. A probe with a permuted second half shows that they count positions. They are not induction heads,
and the outcome expected here at first (one or two heads in the second layer) did not happen on this task.

## Deliverables
- A trained model and its accuracy next to the most the task allows
- Attention pattern of each candidate head
- Ablation table: accuracy before and after for each head
- The permuted-copy probe: does the head follow the position or the token?

## Solution

`src/experiments/exp1_induction_heads.py`, with the shared detector in `src/experiments/induction_detection.py`.

1. **Data**: `make_repeated_token_data` draws a random prefix and repeats it.
2. **Model**: `AttentionOnlyTransformer`, two layers, no MLP.
3. **Detection**: the copy-offset mass above, with the mass on the previous token as a control.
4. **Causal ablation**: `causal_ablation`, one head at a time, before `W_O`.

```bash
python -m src.experiments.exp1_induction_heads --quick   # smoke run, a few minutes on a CPU
```

> **Corrected 2026-12-27.** This page still gave as its solution the detector retracted on 2026-10-19 (it measured the previous
> token) and an ablation that zeroed the output of `W_O`. Both mistakes are in the
> [Honesty Ledger](../../../portfolio/LEDGER.md). The code above was rewritten with an AI assistant and is executed as shown.

## Reference
Olsson, Elhage, Nanda et al., "In-context Learning and Induction Heads," Transformer Circuits Thread (Anthropic), 2022.

## Links

- [[vault/04_nlp_and_transformers/notes/induction-heads]] — the theory note on induction head formation, prefix-matching, and the attention pattern.
- [[vault/04_nlp_and_transformers/notes/activation-patching]] — the causal intervention technique used in this exercise to confirm that detected induction heads are causally necessary.

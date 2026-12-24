---
tags: [phase/4, type/lesson, state/review, research/experiment]
MI-core: "The single most important abstraction in mechanistic interpretability: every attention head computes two separate functions."
---

# QK/OV Circuit Decomposition — The Central Abstraction

## The Core Insight (Elhage et al. 2021)
Every attention head computes TWO separate functions:
- **QK circuit** (Query-Key): determines *which* tokens to attend to
- **OV circuit** (Output-Value): determines *what* to copy from those tokens

For one head with matrices $W_Q, W_K, W_V$ (each $d_{head} \times d_{model}$) and $W_O$ ($d_{model} \times
d_{head}$), and residual vectors $x_i$ as columns:

$$A_{ij} = \text{softmax}_{j \le i}\left(\frac{x_i^T W_Q^T W_K x_j}{\sqrt{d_{head}}}\right), \qquad
out_i = \sum_j A_{ij} \, W_O W_V \, x_j$$

- $W_{QK} = W_Q^T W_K$ is a bilinear form: how much position $i$ wants to read position $j$.
- $W_{OV} = W_O W_V$ is a linear map: what reading a position writes into the stream.

PyTorch's `nn.Linear` stores weights as (out, in), so these are `W_Q.T @ W_K` and `W_O @ W_V`. Libraries that
store (in, out), such as TransformerLens, write `W_Q @ W_K.T` and `W_V @ W_O`.

## Why This Matters for MI

- **QK circuit analysis:** If we understand what features cause a head to attend to certain positions, we understand one part of the algorithm
- **OV circuit analysis:** If we understand what features the head copies from attended positions, we understand the other part
- **Separate analysis, joint training:** the two matrices share no parameters, so each can be read on its own. They are trained together by one loss, and a head with a clear pattern can still write something useless

## Residual Stream Perspective

The residual stream at layer L is:
$$x^L = x^{L-1} + attention\_output^L + mlp\_output^L$$

Each head reads from the same residual stream (via QK and OV circuits) and writes back to it. The stream is the communication channel — layers don't talk to each other directly, they all read and write to the same shared space.

## Virtual Attention Heads

Head B, in a later layer, can read what head A wrote through any of its three inputs (Elhage et al. 2021):

- **Q-composition:** A changes where B looks *from*. A pointer: "the token I need follows position p".
- **K-composition:** A changes how a position looks *to* B. The textbook induction head: a previous-token head
  writes "after me came from A" into the key.
- **V-composition:** A changes *what* B copies. This is the "virtual attention head", $W_{OV}^B W_{OV}^A$.

[Rung 1](../../../portfolio/projects/rung-1-induction-heads/index.md) finds models of one task that copy through
the query, through the key, or through key and value together.

## Practical Analysis Steps

1. **Compute $W_{QK}$** for each head: the bilinear form behind attention
2. **Compute $W_{OV}$** for each head: what gets copied
3. **Project both into the vocabulary/unembedding space** to understand what features matter
4. **Use the logit lens** to read intermediate states: project residual stream → unembed space

## Links

- [[vault/04_nlp_and_transformers/notes/induction-heads]]
- [[vault/04_nlp_and_transformers/proofs/logit-lens]]
- [[vault/04_nlp_and_transformers/notes/activation-patching]]

---
tags: [type/lesson, phase/4, state/review]
---

# Path Patching — Tracing Causal Edges

## Activation patching vs path patching

| Method | What it measures | Level |
|--------|-----------------|-------|
| Activation patching | Replace a node's activation at a specific position | Node-level |
| Path patching | Replace a specific *edge* between two nodes | Edge-level |
| Attribution patching | Approximate patching via gradients | Approximate |

Path patching isolates the causal contribution of a **specific computational path**, e.g., "head L0H1 → head L1H2" rather than "all paths through L0H1".

## How it works

To measure the edge from a **sender** head to a **receiver** (a later head's query, key or value, or the
logits):

1. Run the clean and the corrupted prompt and store every activation.
2. Run the clean prompt with the sender's output taken from the corrupted run and **every other head frozen**
   at its clean value. Record what the receiver would now read.
3. Run the clean prompt once more, changing only that input of the receiver, and let everything after it
   recompute.
4. The change of the metric is the effect of that one edge.

When the receiver is the logits, step 3 is just the final LayerNorm and the unembedding: replace the sender's
contribution to the last residual vector. That is `run_path_patching_to_logits` in this repository, and the
result is the head's **direct effect**.

## Why it matters for circuit discovery

Activation patching tells you "this head matters" but not "what does it communicate to." Path patching traces the **information flow** through the residual stream:

```
Input → L0H1 (attends to prev token) → resid_mid → L1H2 (reads resid_mid and predicts)
```

Without path patching, you know L0H1 and L1H2 are both important. With path patching, you know L0H1 → L1H2 is the specific circuit edge.

## MI forward link

Path patching is the most precise causal tool in circuit analysis — it isolates individual edges in the computational graph. Combined with QK/OV circuit decomposition (which tells you *what* each head computes), path patching tells you *where* the computation flows. This is the closest MI gets to a complete circuit diagram.

## References
- Wang et al., *Interpretability in the Wild: a Circuit for Indirect Object Identification in GPT-2 small* (ICLR 2023)
- Goldowsky-Dill et al., *Localizing Model Behavior with Path Patching* (2023)

## Links

- [[vault/04_nlp_and_transformers/notes/activation-patching]]
- [[vault/04_nlp_and_transformers/proofs/circuit-analysis-complete]]

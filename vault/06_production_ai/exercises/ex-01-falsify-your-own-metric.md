---
tags: [type/exercise, phase/6, state/review]
skill: falsifiable-metrics
created: 2026-08-02
authorship: user
---

# Exercise: Falsify Your Own Metric

## Goal / skill it demonstrates

Before trusting a metric's output, compute its **ceiling** under an implementation you
already believe is correct and its **floor** under one that knows nothing. If your reading is not clearly
above the floor, the metric is unfalsifiable — a bad run and a good run can both read as failure, and you have
no way to tell them apart from the number alone. This is the meta-lesson behind Rung 3's
bug (see [[vault/05_llm_engineering/proofs/superposition-setup-validity]]): the old
`feature_recovery_rate` metric returned ~0.05–0.25 even when I *knew*, from a second,
independent computation, that the encoder was representing the right features.

## Setup

Take the old, retired metric:

```python
import numpy as np

def feature_recovery_rate(W_gt: np.ndarray, W_enc: np.ndarray, threshold: float = 0.9) -> float:
    """Fraction of ground-truth features with a best-matching encoder
    direction above `threshold` cosine similarity."""
    W_enc_norm = W_enc / (np.linalg.norm(W_enc, axis=1, keepdims=True) + 1e-8)
    cos_sim = W_gt @ W_enc_norm.T
    best_match = cos_sim.max(axis=1)
    return float((best_match > threshold).mean())
```

## Solution

**Step 1 — pick an implementation you already trust is correct, by construction.**
Take `n_features=5` orthonormal ground-truth directions in `R^5` (`W_gt = I`), and an
encoder that has learned them *exactly*: `W_enc = I` too. This is monosemantic by
construction — there is no more "correct" an encoder can be.

**Step 2 — compute the metric by hand.**
`cos_sim = W_gt @ W_enc.T = I @ I = I`. `best_match = cos_sim.max(axis=1)` — the diagonal
of the identity, so every entry is exactly `1.0`. `(best_match > 0.9).mean() = 1.0`. Ceiling
checks out here: a *perfect* orthogonal encoder does score `1.0`.

**Step 3 — now compute its floor, for the setup the old code actually trained under.**
`W_gt` is a *random* matrix: 20 directions in `R^5`. What does the metric read for an encoder that has learned **nothing**, 20
other random directions?

```python
import numpy as np

rng = np.random.default_rng(0)

def directions(n=20, d=5):
    w = rng.standard_normal((n, d))
    return w / np.linalg.norm(w, axis=1, keepdims=True)

best = np.array([(directions() @ directions().T).max(axis=1) for _ in range(4000)])
rates = (best > 0.9).mean(axis=1)
print(f"mean best cosine {best.mean():.2f}, recovery rate {rates.mean():.2f}")   # 0.76, 0.13
print("90% of random encoders score between", np.quantile(rates, [0.05, 0.95]))  # 0.00 and 0.25
```

With 20 candidates in 5 dimensions something is always close. An encoder that learned nothing scores 0.13 on average, and
anywhere from 0.00 to 0.25.

**Step 4 — compare with what the metric had reported.** Between 0.05 and 0.25, for the broken setup and for the repaired one.
That is the range of random directions: the number carried no information about either. The ceiling is not the problem, since an
encoder equal to `W_gt` scores 1.0. The problem is that in the repaired setup `W_gt` is a second random matrix the model is never
shown, so a perfect model has no reason to approach it.

> **Corrected 2026-12-27.** Steps 3 and 4 used to argue that the ceiling was 0.15 to 0.30 "by pigeonhole", and quoted
> cosines of 0.8 to 0.9 from Elhage et al. that the paper does not report. The ceiling is 1.0; it is the *floor* that had never been
> computed. The simulation was written with an AI assistant.

## What I learned doing it

A metric with an unknown floor and ceiling is not yet a metric — it's a number. The fix in Rung 3
wasn't to raise the threshold or lower it; it was to replace the metric with observables
that don't need an external comparison at all (`n_represented`, `dimensionality`, both
computed straight from the encoder — see
[[vault/04_nlp_and_transformers/notes/superposition-and-feature-capacity]]). The general habit
this leaves me with: **before running an experiment, write down what the metric should read
under an implementation I already believe is right, and under a random one.** If I can't compute those numbers, I
don't yet understand my own metric well enough to interpret its output.

## Linked skill
- [[vault/00_meta/02_skill-tree]] → item: Toy Models of Superposition (Research Skills section)
- [[vault/05_llm_engineering/proofs/superposition-setup-validity]]
- [[vault/06_production_ai/notes/results-manifests-and-provenance]]

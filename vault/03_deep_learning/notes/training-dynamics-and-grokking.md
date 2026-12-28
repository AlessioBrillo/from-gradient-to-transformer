---
tags: [phase/3, type/lesson, state/review]
MI-forward-link: "Grokking is the single most important training-dynamics phenomenon for MI: it reveals how circuits form, compete, and consolidate. Understanding optimization is essential for reproducing grokking."
---

# Training Dynamics and Grokking — Notes

## Why Grokking Matters for MI
Grokking (Power et al. 2022) is the phenomenon where a model memorizes the training data first (train loss → 0, val loss stays high) and then suddenly generalizes (val loss drops to near zero). This delayed generalization hides three phases:

1. **Memorization:** the training equations are fitted by a high-norm lookup
2. **Circuit formation:** the general circuit grows *while validation loss is still high*. Nothing shows in
   the usual curves, which is why progress measures are needed
3. **Cleanup:** weight decay removes the memorized part, and only now validation loss falls

## Key Ingredients for Grokking

**Weight decay is the engine.** Without it, grokking on this task is much slower or absent within ordinary budgets. Weight decay creates constant pressure toward lower-norm solutions — and the generalizing circuit (Fourier decomposition for modular addition) has lower norm than memorization.

**AdamW vs Adam:** The decoupled weight decay in AdamW is critical because it shrinks the weights directly instead of adding an L2 term to the gradient, so the decay is never divided by the adaptive denominator. This means weight decay doesn't conflict with the adaptive learning rate.

**What is not needed.** Nanda et al. use full-batch AdamW with a constant learning rate, no LayerNorm and no
normalization of the embeddings. This repository's own protocol has a cosine schedule, LayerNorm and unit-norm
embeddings, and also groks. An earlier version of this note called normalization "non-negotiable" and credited
it to Nanda et al.; both were wrong.

## Progress Measures
- **Restricted loss:** keep only the key frequencies in the logits. It falls when the circuit works
- **Excluded loss:** remove them. It rises when the model stops relying on memorization
- **Sparsity of the Fourier spectrum** (Nanda et al. use the Gini coefficient; this repository counts the
  frequencies holding 90% of the energy)
- **Total weight norm:** falls sharply during cleanup

## The Three Phases in Detail

### Phase 1: Memorization
- Train loss → 0 quickly
- Val loss stays at random chance (~log(P))
- The embedding norm is high: the model assigns large vectors to each input token individually
- Fourier representation is dense: all frequencies have similar weight

### Phase 2: Circuit formation
- Validation loss is still high, so the curves look like memorization
- Excluded loss rises, restricted loss begins to fall, a few frequencies grow

### Phase 3: Cleanup
- The weight norm falls and validation loss drops: this is the visible "grokking"
- A handful of frequencies remains

Whether this ordering can be shown with one simple rule is another matter: the rule tried here failed
([ADR-0044](../../../docs/adr/0044-grokking-restricted-excluded-loss.md)).

## Practical Takeaways for Reproducing Grokking
1. Use strong weight decay (1.0 here and in Nanda et al.) and expect the time to generalize to depend on it
2. Count optimizer steps, not epochs: full batch and small batches differ by orders of magnitude
3. Measure sparsity by energy, never by summed magnitude ([Rung 2](../../../portfolio/projects/rung-2-grokking/index.md))
4. Run several seeds: the generalization time varies widely

## Links

- [[vault/07_capstone/_MOC]] — the capstone grokking experiment that reproduces this phenomenon
- [[vault/02_classical_ml/notes/bias-variance-and-evaluation]] — generalisation metrics that diagnose memorisation vs generalisation
- [[vault/00_meta/01_roadmap]] — where grokking fits in the broader curriculum arc

---
tags: [type/lesson, phase/4, state/review]
---

# Scaling Laws — Kaplan & Chinchilla

## The core finding
Over the measured range, transformer loss falls as a **power law** in parameters, data and compute, and depends only weakly on the shape of the model. For a fixed compute budget there is an optimal split between a bigger model and more data.

## Kaplan et al. (2020) — OpenAI
```
L(N) ∝ N^(-0.076)      L(D) ∝ D^(-0.095)      L(C) ∝ C^(-0.050)
```
- **Key claim**: put most extra compute into a **bigger** model and stop well before convergence. Ten times the
  compute goes to about 5.4× the parameters (N ∝ C^0.73) and 1.9× the data

## Chinchilla (2022) — DeepMind
- Retested scaling laws on a larger sweep
- **Key revision**: parameters and data should grow **together** (both ∝ √C). Large models of the time were
  undertrained: too many parameters, too few tokens
- **Rule of thumb**: with C ≈ 6ND and D ≈ 20N, N ≈ √(C / 120)
- Chinchilla (70B, 1.4T tokens) beat Gopher (280B, 300B tokens) at about the same training compute. One
  reason for the disagreement: Kaplan used a learning-rate schedule not matched to each run's length

## Practical implications

The rule of thumb, computed:

| Compute | Parameters | Tokens |
|--------|---------------|-------------------|
| 1e21 FLOP | 2.9B | 58B |
| 1e22 FLOP | 9.1B | 183B |
| 1e23 FLOP | 29B | 577B |
| 1e24 FLOP | 91B | 1.8T |

## Current best practice
- **Llama 1**: 7B on 1.0T tokens, 65B on 1.4T: past the Chinchilla ratio for the small model, near it for the large
- **Llama 3**: 8B and 70B on 15T tokens, both far past it. Extra training compute buys a smaller model that is cheaper to run
- **Training recipe**: weight decay ~0.1, AdamW, cosine LR, gradient clipping 1.0

## MI forward link
The laws predict the loss, not the circuits. Whether features get easier to find as models grow is an open
question; Bricken et al. found interpretable features by training dictionaries, not in single neurons.

## References
- Kaplan et al., *Scaling Laws for Neural Language Models* (2020)
- Hoffmann et al., *Training Compute-Optimal Large Language Models* (Chinchilla, 2022)
- Bricken et al., *Towards Monosemanticity: Decomposing Language Models With Dictionary Learning* (2023)

## Links

- [[vault/03_deep_learning/notes/training-dynamics-and-grokking]]
- [[vault/00_meta/01_roadmap]]

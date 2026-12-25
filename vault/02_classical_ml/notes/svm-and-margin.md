---
tags: [phase/2, type/lesson, state/review]
MI-forward-link: "SVM's maximum-margin intuition maps directly to how attention heads separate features in the residual stream."
---

# Support Vector Machines — Notes

## Core Idea
Find the hyperplane that maximizes the margin — the distance between the decision boundary and the nearest data points (support vectors).

## Primal Form (Hard Margin)
min ½||w||² subject to yᵢ(w·xᵢ + b) ≥ 1 for all i

The constraint says: all points must be on the correct side and at least distance 1/||w|| from the boundary.

## Soft Margin (Slack Variables)
min ½||w||² + C Σ ξᵢ subject to yᵢ(w·xᵢ + b) ≥ 1 - ξᵢ, ξᵢ ≥ 0

C controls the tradeoff: large C → hard margin (fewer violations), small C → soft margin (more tolerance).

## Dual Form and Kernel Trick
The dual optimization depends only on dot products between data points:
max Σ αᵢ - ½ Σᵢⱼ αᵢαⱼyᵢyⱼ(xᵢ·xⱼ) subject to Σ αᵢyᵢ = 0 and 0 ≤ αᵢ (≤ C with slack)

Replace xᵢ·xⱼ with K(xᵢ, xⱼ) to get the kernel trick:
- Linear: K(x, z) = x·z
- Polynomial: K(x, z) = (γx·z + r)^d
- RBF: K(x, z) = exp(-γ||x-z||²)

## Support Vectors
Only the points on the margin, and with slack those inside it or misclassified, have αᵢ > 0. All other points can be removed without changing the model.

## MI Forward Link
The useful link is the kernel view: a kernel machine scores a new point by a weighted sum of similarities to stored points,
and attention outputs a weighted sum of values with weights from query-key similarity. The differences matter: attention
learns its similarity (QK), normalizes it with a softmax, and has nothing like a maximum margin.

## Links

- [[vault/04_nlp_and_transformers/notes/qk-ov-circuits]] — margin intuition for separating features maps directly to how QK circuits separate relevant from irrelevant information in the residual stream.
- [[vault/04_nlp_and_transformers/_MOC]] — Phase 4 master note on NLP, transformers, and mechanistic interpretability.

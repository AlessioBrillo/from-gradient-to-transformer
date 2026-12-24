---
tags: [type/moc, phase/1, state/consolidated]
state: consolidated
created: 2026-06-18
---

# Phase 1 · Foundations — MOC

Index and links for this phase. Detailed topics/resources/exercises: see [[vault/00_meta/01_roadmap]] (corresponding section).

## Notes (lessons)
- [[vault/01_foundations/notes/vectors-and-linear-transformations|Vectors and Linear Transformations]]
- [[vault/01_foundations/notes/linear-combinations-span-and-basis|Linear Combinations, Span, and Basis Vectors]]
- [[vault/01_foundations/notes/general-2x2-matrix-as-transformation|General 2×2 Matrix as Transformation]]
- [[vault/01_foundations/notes/three-dimensional-linear-transformations|Three-Dimensional Linear Transformations]]
- [[vault/01_foundations/notes/matrix-multiplication-as-composition|Matrix Multiplication as Composition]]
- [[vault/01_foundations/notes/determinant-and-area-scaling|Determinant and Area Scaling]]
- [[vault/01_foundations/notes/identity-and-inverse-matrices|Identity and Inverse Matrices]]
- [[vault/01_foundations/notes/column-space-and-null-space|Column Space and Null Space]]
- [[vault/01_foundations/notes/nonsquare-matrices-as-transformations|Nonsquare Matrices as Transformations]]
- [[vault/01_foundations/notes/dot-products-and-duality|Dot Products and Duality]]
- [[vault/01_foundations/notes/numpy-basics-for-linear-algebra|NumPy Basics for Linear Algebra]]
- [[vault/01_foundations/notes/change-of-basis|Change of Basis]]
- [[vault/01_foundations/notes/eigenvalues-and-eigenvectors|Eigenvalues and Eigenvectors]]
- [[vault/01_foundations/notes/abstract-vector-spaces|Abstract Vector Spaces]]
- [[vault/01_foundations/notes/derivatives-and-gradient-descent|Derivatives and Gradient Descent]]
- [[vault/01_foundations/notes/chain-rule-and-backpropagation|Chain Rule and Backpropagation]]
- [[vault/01_foundations/notes/key-activation-functions-and-derivatives|Key Activation Functions and Their Derivatives]]
- [[vault/01_foundations/notes/numerical-gradient-check|Numerical Gradient Check]]
- [[vault/01_foundations/notes/probability-basics-for-ml|Probability Basics for ML]]
- [[vault/01_foundations/notes/maximum-likelihood-estimation|Maximum Likelihood Estimation]]
- [[vault/01_foundations/notes/bayesian-thinking-and-regularization|Bayesian Thinking and Regularization]]
- [[vault/01_foundations/notes/entropy-cross-entropy-and-kl-divergence|Entropy, Cross-Entropy, and KL Divergence]]
- [[vault/01_foundations/notes/mutual-information-and-representation-learning|Mutual Information and Representation Learning]]
- [[vault/01_foundations/notes/pandas-for-data-preparation|pandas for Data Preparation]]
- [[vault/01_foundations/notes/data-visualization-essentials|Data Visualization Essentials]]
- [[vault/01_foundations/notes/sql-for-data-pipelines|SQL for Data Pipelines]]
- [[vault/01_foundations/notes/eulers-number-and-exponential|Euler's Number and the Exponential Function]]
- [[vault/01_foundations/notes/integration-and-fundamental-theorem|Integration and the Fundamental Theorem of Calculus]]
- [[vault/01_foundations/notes/higher-order-derivatives-and-taylor-series|Higher-Order Derivatives and Taylor Series]]
- [[vault/01_foundations/notes/git-and-reproducible-environments|Git and Reproducible Environments]]
- [[vault/01_foundations/notes/data-pipeline-fundamentals|Data Pipeline Fundamentals]]
- [[vault/01_foundations/notes/convex-optimization-basics|Convex Optimization Basics]]
- [[vault/01_foundations/notes/positive-definite-matrices|Positive Definite Matrices and Quadratic Forms]]
- [[vault/01_foundations/notes/lagrange-multipliers|Lagrange Multipliers and KKT Conditions]]
- [[vault/01_foundations/notes/singular-value-decomposition|Singular Value Decomposition (SVD) — In Depth]]
- [[vault/01_foundations/notes/bias-variance-decomposition|Bias-Variance Decomposition]]

## Exercises
- [[vault/01_foundations/exercises/2d-transformation-analysis|2D Transformation Analysis]]
- [[vault/01_foundations/exercises/dot-products-norms-and-basis-change|Dot Products, Norms, and Change of Basis]]
- [[vault/01_foundations/exercises/gradient-verification|Gradient Verification]]
- [[vault/01_foundations/exercises/cross-entropy-from-first-principles|Cross-Entropy from First Principles]]
- [[vault/01_foundations/exercises/maximum-likelihood-estimation-in-practice|Maximum Likelihood Estimation in Practice]]
- [[vault/01_foundations/exercises/probability-sampling-and-expectation|Probability Sampling and Expectation]]
- [[vault/01_foundations/exercises/pipeline-eda-and-visualization|End-to-End EDA and Visualization Pipeline]]
- [[vault/01_foundations/exercises/sql-queries-for-ml|SQL Queries for ML Pipelines]]
- [[vault/01_foundations/exercises/manual-backprop-mlp|Manual Backpropagation Through a 2-Layer MLP]]
- [[vault/01_foundations/exercises/svd-image-compression|SVD Image Compression]]

## Proofs to myself
- [[vault/01_foundations/proofs/linear-algebra-foundations|Linear Algebra Foundations]]
- [[vault/01_foundations/proofs/chain-rule-and-gradient-check|Chain Rule and Gradient Check]]
- [[vault/01_foundations/proofs/probability-and-mle|Probability and MLE]]
- [[vault/01_foundations/proofs/information-theory-foundations|Information Theory Foundations]]
- [[vault/01_foundations/proofs/pandas-eda-proof|pandas + EDA Pipeline]]
- [[vault/01_foundations/proofs/sql-data-fundamentals|SQL and Data Fundamentals]]
- [[vault/01_foundations/proofs/convex-optimization|Convex Optimization]]
- [[vault/01_foundations/proofs/lagrange-multipliers|Lagrange Multipliers and KKT]]
- [[vault/01_foundations/proofs/svd-foundations|Singular Value Decomposition (SVD)]]
- [[vault/01_foundations/proofs/bias-variance-decomposition|Bias-Variance Decomposition]]

## Phase checklist → [[vault/01_foundations/checklist]]

## MI Forward-Links

These connections bridge Phase 1 foundations to mechanistic interpretability concepts used in later phases:

| Foundation Concept | MI Connection |
|-------------------|---------------|
| Vector spaces, span, basis | The [residual stream](../04_nlp_and_transformers/_MOC.md) is a shared vector space; every layer reads and writes to it |
| Change of basis | Projecting activations onto feature directions; [logit lens](../04_nlp_and_transformers/_MOC.md) as projection onto vocabulary basis |
| Matrix multiplication as composition | [QK/OV circuits](../04_nlp_and_transformers/_MOC.md) compose to implement attention head functions |
| Low-rank matrices / SVD | Attention heads are low-rank operations: QK and OV circuits as factorizations |
| Eigenvalues / eigenvectors | Understanding feature directions and the geometry of [superposition](../04_nlp_and_transformers/_MOC.md) |
| Norms and distances | Measuring activation magnitudes, feature separation in attention space |
| Cross-entropy / KL divergence | The loss landscape that drives [grokking dynamics](../03_deep_learning/_MOC.md) and circuit formation |
| Gradient chain rule | [Attribution patching (AtP)](../04_nlp_and_transformers/_MOC.md) uses gradients to approximate causal effects |
| PCA / dimensionality reduction | Conceptual ancestor of [sparse autoencoders](../07_capstone/README.md) |
| Bias-variance decomposition | Maps to memorization vs. generalization in [grokking](../07_capstone/README.md) |
| Convex optimization | Understanding loss landscapes, optimization dynamics in [training](../03_deep_learning/_MOC.md) |

## Links
- ⬅️ [[vault/00_meta/00_home|Home]]
- 🔬 [[vault/04_nlp_and_transformers/_MOC|Phase 4 — Where MI concepts are studied in depth]]
- 🔬 [[vault/07_capstone/README|Capstone — Apply everything to train + reverse-engineer]]

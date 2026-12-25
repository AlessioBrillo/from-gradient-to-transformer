---
tags: [phase/2, type/lesson, state/review]
MI-forward-link: "Gini impurity maps to attention entropy as a measure of how diffused/pure a head's focus is."
---

# Decision Trees — Notes

## Core Idea
Partition the feature space recursively into axis-aligned regions. Each leaf predicts the majority class (classification) or mean value (regression) of training samples that fall into it.

## Splitting Criteria

**Gini impurity** (classification):
- For a node with class distribution p = [p₁, p₂, ..., pₖ]: Gini(p) = 1 - Σ pᵢ²
- Range: [0, 1-1/k], 0 = pure, higher = impure
- Interpretation: probability of misclassifying a random sample if we label it randomly per-class distribution

**Entropy** (classification):
- H(p) = - Σ pᵢ log(pᵢ)
- Range: [0, log(k)]
- In practice it usually grows trees very similar to Gini's

**MSE** (regression):
- Var(y) in the node
- Pooled variance after split = weighted average of child variances

**Information Gain** = parent_impurity - weighted_avg(child_impurities)

## Key Hyperparameters
- max_depth: stop splitting at depth
- min_samples_split: don't split nodes with fewer samples
- min_samples_leaf: don't create leaves with fewer samples
- max_features: randomly sample features at each split (Random Forest's core trick)

## Bias-Variance in Trees
- Deep trees: low bias, high variance (overfit)
- Shallow trees: high bias, low variance (underfit)
- Random forests average deep trees and mainly reduce variance; boosting adds shallow trees and mainly reduces bias

## Pruning
Cost-complexity pruning: minimize impurity + α * |leaves|. Higher α → smaller tree.

## MI Forward Link
Attention entropy (how diffused a head's focus is) is conceptually related to Gini impurity. An attention head that strongly attends to one position is "pure" (low entropy); one that distributes attention evenly is "impure" (high entropy). Do not confuse Gini impurity with the Gini *coefficient*, a measure of inequality that Nanda et al. (2023) use for the sparsity of a Fourier spectrum.

## See also
- [[vault/01_foundations/notes/entropy-cross-entropy-and-kl-divergence|Entropy, Cross-Entropy, and KL Divergence]] — entropy as a splitting criterion is the same information-theoretic quantity defined here.
- [[vault/02_classical_ml/notes/bias-variance-and-evaluation|Bias/Variance and Evaluation]] — depth and cost-complexity pruning are the knobs that move a tree along the bias/variance axis.
- [[vault/02_classical_ml/proofs/trees-ensembles-pca|Decision Trees, Ensembles, and PCA]] — the gate proof that reconstructs splitting criteria and bagging variance reduction from memory.

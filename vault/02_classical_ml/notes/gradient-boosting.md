---
tags: [type/lesson, phase/2, state/review]
---

# Gradient Boosting

## Core idea
Sequential ensemble: each new tree corrects the **residuals** of the previous ensemble. Unlike bagging (parallel independent trees), boosting is additive and greedy.

- **Weak learner**: shallow tree (stump or depth 2–5)
- **Loss**: squared error → fit residuals; logistic → fit pseudo-residuals (gradient of log loss)
- **Shrinkage**: scale each tree by learning rate η < 1 — reduces overfit, needs more trees

## Algorithm sketch
```
F_0(x) = argmin_γ Σ L(y_i, γ)
for m = 1..M:
  r_im = -[∂L(y_i, F(x_i)) / ∂F(x_i)]      ← gradients (pseudo-residuals)
  fit tree h_m on {(x_i, r_im)}
  ρ_m = argmin_ρ Σ L(y_i, F_{m-1}(x_i) + ρ · h_m(x_i))     ← line search
  F_m(x) = F_{m-1}(x) + η · ρ_m · h_m(x)
```

## XGBoost innovations
- **Second-order** Taylor expansion of loss (Newton boosting)
- **Regularized** objective: γT + ½λΣwⱼ² (T = leaves)
- **Column/row subsampling** (like RF)
- Built-in missing-value handling, quantile-based split finding

## LightGBM
- **GOSS**: Gradient-based One-Side Sampling — keep large-gradient instances, randomly sample small-gradient ones and up-weight them to compensate
- **EFB**: Exclusive Feature Bundling — one-hot features rarely co-occur → bundle into one
- Histogram-based splits (discretize continuous → 256 bins) — much faster

## MI forward link
Both a boosted model and a transformer's residual stream are sums of many small contributions, so in both one can ask how
much each term adds to the output (direct logit attribution). The analogy stops there: trees are added one at a time to fit
what is left, while all heads are trained together, and a later head reads what earlier ones wrote.

## See also
- [[vault/02_classical_ml/notes/decision-trees|Decision Trees]] — each boosting round fits a shallow tree to the current residuals, so the tree's inductive bias is what boosting is built from.
- [[vault/02_classical_ml/notes/bias-variance-and-evaluation|Bias/Variance and Evaluation]] — the shrinkage-vs-tree-count tradeoff and depth limits are bias/variance decisions, not implementation details.
- [[vault/01_foundations/notes/bayesian-thinking-and-regularization|Bayesian Thinking and Regularization]] — XGBoost's regularized objective is shrinkage plus L2, the same regularization family as weight decay.

## References
- Friedman, *Greedy Function Approximation: A Gradient Boosting Machine* (2001)
- Chen & Guestrin, *XGBoost* (KDD 2016)
- Ke et al., *LightGBM* (NIPS 2017)

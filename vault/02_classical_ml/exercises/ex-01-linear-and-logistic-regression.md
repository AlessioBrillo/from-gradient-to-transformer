---
tags: [type/exercise, phase/2, state/review]
skill: Linear/logistic regression
created: 2026-07-05
authorship: user
---

# Exercise: Linear and Logistic Regression

## Goal / skill it demonstrates
Implement linear regression and logistic regression from scratch, verify correctness against scikit-learn, visualize decision boundaries, and connect the geometry to attention-based separation in transformers.

## Instructions

### Part 1 — Linear Regression (SVD vs SGD)

1. Generate a synthetic regression dataset: `X, y = make_regression(n_samples=200, n_features=5, noise=2.0, seed=42)` from `src.data.datasets`.
2. Fit `LinearRegression(solver="svd")` from `src.models.linear_model` and compare coefficients with `sklearn.linear_model.LinearRegression`.
3. Fit `LinearRegression(solver="sgd")` with `lr=0.01, epochs=500`. Plot the training loss curve. Does it converge to the SVD solution? Within what tolerance?
4. **Question:** one sample has 5 features with values [0.1, -2.5, 4.0, 0.0, 1.0]. Predict its target with our two solvers and with sklearn. Do they agree?

### Part 2 — Logistic Regression on Moons

1. Generate: `X, y = make_moons(n_samples=300, noise=0.2, seed=42)`.
2. Train `LogisticRegression(C=1.0)` from our implementation. Plot the decision boundary (hint: contour of `decision_function(X) = 0`). Which points are closest to the boundary? (Logistic regression uses all points; only an SVM is defined by the closest ones.)
3. Same with `LogisticRegression(C=100.0)`. How does the boundary change? Why?
4. Compare our accuracy and F1 score with `sklearn.linear_model.LogisticRegression` on a held-out test set.

### Part 3 — Feature Weights & Decision Geometry

For the moon dataset, inspect the learned coefficients `model.coef_`. Which feature contributes more to the decision? Visualize the projection of data onto the weight direction — this is analogous to how an **attention head projects queries onto a key direction** in the QK circuit.

In your own words: **"If the feature weights w define a direction in input space that separates classes, what is the analogous direction in a transformer attention head?"** (Hint: the QK circuit computes a dot product between query and key — what does that dot product "separate"?)

## Solution

```python
from src.data.datasets import make_regression, make_moons, train_test_split
from src.models.linear_model import LinearRegression, LogisticRegression
from src.evaluation.metrics import accuracy_score, f1_score
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

Path("figures").mkdir(exist_ok=True)

# Part 1
X, y = make_regression(n_samples=200, n_features=5, noise=2.0, seed=42)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, seed=42)

lin_svd = LinearRegression(solver="svd").fit(X_train, y_train)
lin_sgd = LinearRegression(solver="sgd").fit(X_train, y_train, lr=0.01, epochs=500, seed=42)

# Compare coefficients
print("SVD coef:", lin_svd.coef_)
print("SGD coef:", lin_sgd.coef_)
print("Max diff:", np.max(np.abs(lin_svd.coef_ - lin_sgd.coef_)))

# Part 2
X, y = make_moons(n_samples=300, noise=0.2, seed=42)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, seed=42)

log_reg = LogisticRegression(C=1.0).fit(X_train, y_train, lr=0.1, epochs=2000, seed=42)
preds = log_reg.predict(X_test)
acc = accuracy_score(y_test, preds)
f1 = f1_score(y_test, preds)
print(f"LogReg on moons: acc={acc:.3f}, f1={f1:.3f}")
print(f"Weights: {log_reg.coef_}, intercept: {log_reg.intercept_:.3f}")

# Part 3 — Decision boundary plot
xx, yy = np.meshgrid(np.linspace(X[:, 0].min()-0.5, X[:, 0].max()+0.5, 200),
                     np.linspace(X[:, 1].min()-0.5, X[:, 1].max()+0.5, 200))
Z = log_reg.decision_function(np.c_[xx.ravel(), yy.ravel()]).reshape(xx.shape)
plt.contourf(xx, yy, Z, levels=20, cmap="RdBu", alpha=0.6)
plt.contour(xx, yy, Z, levels=[0], colors="k", linewidths=2)
plt.scatter(X[:, 0], X[:, 1], c=y, cmap="bwr", edgecolors="k", s=20)
plt.title("Logistic Regression Decision Boundary on Moons")
plt.savefig("figures/ex01_logreg_moons.png", dpi=150)
plt.close()
```

## MI Forward Link: My Answer

The feature weight vector w in logistic regression defines a direction in input space.
The signed distance from a point to the decision boundary is X · w + b.
An attention score is also a dot product, between a query and a key. For one fixed query it is linear in the key, like the
logit above. The difference matters: the query changes with the input, so the score is bilinear, and the softmax compares
positions with each other instead of comparing one point with a threshold.

It is an analogy, not an identity. What Elhage et al. show is that a head splits into two parts: **QK decides where to look, OV decides what to copy from there**.

## What I learned doing it
- SVD solver is exact but costs O(n d²) time; SGD scales to large data
- Logistic regression without enough regularization overfits on separable data (weights explode)
- A linear decision boundary and an attention score both start from a dot product; what is done with it differs

## Linked skill
- [[vault/00_meta/02_skill-tree]] → Linear/logistic regression
- [[vault/04_nlp_and_transformers/_MOC|Phase 4 — QK/OV connection]]

## Links

- [[vault/02_classical_ml/proofs/linear-logistic-regression]] — the formal proof that this exercise verifies in code.
- [[vault/04_nlp_and_transformers/notes/qk-ov-circuits]] — QK/OV decomposition paper; an attention score is a dot product too, with a query that depends on the input.

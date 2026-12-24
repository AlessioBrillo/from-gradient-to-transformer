---
tags: [phase/2, type/lesson, state/review]
MI-forward-link: "The bias/variance tradeoff maps to understanding memorization vs. generalization in grokking. Grokking's three phases correspond to moving from high-variance (memorization) to optimal bias/variance (generalization)."
---

# Bias/Variance and Evaluation — Notes

## Bias-Variance Decomposition
Expected test error = Bias² + Variance + Irreducible Error

For a regression model f̂ trained on dataset D:
- **Bias²**: Error from approximating a complex reality with a simpler model. High bias → underfitting.
- **Variance**: Sensitivity to the particular training set. High variance → overfitting.
- **Irreducible**: Noise in the data itself.

## Learning Curves
- High bias: training error plateaus high, validation error plateaus at similar high level
- High variance: training error near 0, validation error much higher (gap)

## Cross-Validation
k-fold CV: split data into k folds, train on k-1, validate on remaining, repeat k times.
- Stratified: preserve class proportions in each fold
- Grouped: ensure same group (e.g., patient) doesn't appear in train and val

## Metrics Guide
- **Classification**: accuracy (balanced), precision/recall/F1 (imbalanced), ROC-AUC (ranking)
- **Regression**: RMSE (same units as target), MAE (robust to outliers), R² (variance explained)

## Data Leakage
Train/test contamination: information from the test set leaks into training.

Common sources:
- Scaling before split (fit scaler on full data, then split)
- Feature engineering using target statistics
- Temporal leakage (using future data to predict past)

## MI Forward Link
Grokking looks like overfitting that ends: training accuracy is perfect while validation accuracy stays low, and much later
it rises. The analogy with variance is loose. Bias and variance are averages over training sets, while grokking happens
inside one run on one training set. What is measured is that weight decay favours the generalizing solution, which needs
less weight norm ([[vault/03_deep_learning/notes/training-dynamics-and-grokking]]).

## See also
- [[vault/01_foundations/notes/bias-variance-decomposition|Bias-Variance Decomposition]] — the derivation of Bias² + Variance + σ² that this note's metrics and learning curves put to work.
- [[vault/03_deep_learning/notes/training-dynamics-and-grokking|Training Dynamics and Grokking]] — grokking's memorization → circuit-formation → cleanup arc is the bias/variance tradeoff observed inside a single training run.
- [[vault/02_classical_ml/notes/decision-trees|Decision Trees]] — tree depth is the cleanest worked example of trading bias against variance.

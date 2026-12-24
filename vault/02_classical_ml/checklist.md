---
tags: [type/moc, phase/2, state/consolidated]
---

# Checklist — Phase 2 · Classical ML

Operational subset of the [[vault/00_meta/02_skill-tree|skill tree]]. Check an item only with an exercise **+** linked proof. Detailed items: [[vault/00_meta/01_roadmap]].

**MI framing:** PCA/dictionary learning is the conceptual ancestor of sparse autoencoders. SVM margin intuition maps to how attention heads separate representations. Bias/variance diagnosis maps to understanding memorization vs. generalization in grokking.

## Phase gate
- [x] **Proof passed** → I can move to the next phase. (gate proof: [[vault/02_classical_ml/proofs/complete-ml-pipeline]])

## Skills
- [x] Linear regression: closed-form + gradient descent (proof: [[vault/02_classical_ml/proofs/linear-logistic-regression]], exercise: [[vault/02_classical_ml/exercises/ex-01-linear-and-logistic-regression]])
- [x] Logistic regression: decision boundary, probabilistic interpretation (same proof/exercise) — exercise: [[vault/02_classical_ml/exercises/ex-01-linear-and-logistic-regression]]; proof: [[vault/02_classical_ml/proofs/linear-logistic-regression]]
- [x] Decision trees: impurity measures, pruning (proof: [[vault/02_classical_ml/proofs/trees-ensembles-pca]], exercise: [[vault/02_classical_ml/exercises/ex-02-decision-trees-and-ensembles]], code: `src/models/tree_model.py`)
- [x] Random forest: bagging, feature importance (same proof/exercise/code) — exercise: [[vault/02_classical_ml/exercises/ex-02-decision-trees-and-ensembles]]; proof: [[vault/02_classical_ml/proofs/trees-ensembles-pca]]
- [~] Gradient boosting: XGBoost/LightGBM hands-on (note: [[vault/02_classical_ml/notes/gradient-boosting]], exercise: [[vault/02_classical_ml/exercises/ex-04-gradient-boosting-and-naive-bayes]])
- [~] Support Vector Machines: maximum margin, kernel trick — **forward link: circuit intuition (attention separability)** (note: [[vault/02_classical_ml/notes/svm-and-margin]])
- [~] Naive Bayes: probabilistic classifier, conditional independence assumption (note: [[vault/02_classical_ml/notes/naive-bayes]], exercise: [[vault/02_classical_ml/exercises/ex-04-gradient-boosting-and-naive-bayes]])
- [~] Cross-validation: k-fold, stratified, grouped (code: `src/evaluation/metrics.py` — `cross_val_score`) — exercise: [[vault/02_classical_ml/exercises/ex-05-metrics-cross-validation-and-leakage]]; proof: [[vault/02_classical_ml/proofs/cross-validation-estimates-and-leakage]]
- [~] Metrics: accuracy, precision, recall, F1, ROC-AUC, RMSE, MAE (code: `src/evaluation/metrics.py`) — exercise: [[vault/02_classical_ml/exercises/ex-05-metrics-cross-validation-and-leakage]]; proof: [[vault/02_classical_ml/proofs/cross-validation-estimates-and-leakage]]
- [x] Bias/variance diagnosis: learning curves, regularization path (note: [[vault/02_classical_ml/notes/bias-variance-and-evaluation]]) — exercise: [[vault/02_classical_ml/exercises/ex-04-gradient-boosting-and-naive-bayes]]; proof: [[vault/01_foundations/proofs/bias-variance-decomposition]]
- [~] Feature engineering: encoding, scaling, interactions (note: [[vault/02_classical_ml/notes/bias-variance-and-evaluation]])
- [~] Data leakage: detection and prevention (note: [[vault/02_classical_ml/notes/bias-variance-and-evaluation]]) — exercise: [[vault/02_classical_ml/exercises/ex-05-metrics-cross-validation-and-leakage]]; proof: [[vault/02_classical_ml/proofs/cross-validation-estimates-and-leakage]]
- [x] PCA: implementation, variance explanation, connection to SAEs (proof: [[vault/02_classical_ml/proofs/trees-ensembles-pca]], exercise: [[vault/02_classical_ml/exercises/ex-03-pca-and-feature-geometry]], code: `src/models/pca.py`)
- [~] k-means: elbow method, silhouette score (code: `src/models/pca.py` — KMeans class)

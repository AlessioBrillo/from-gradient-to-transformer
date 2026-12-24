---
tags: [moc, skills, checklist]
---

# Your turn — nine exercises to solve without looking

Nine exercises and proofs in this vault were written by an AI assistant (`authorship: claude`,
see [[vault/00_meta/02_skill-tree]]). They stay as reference. A skill they cover is only `[x]` when
a solution **written by the repository owner** exists next to them.

How to use this page: for each row, close the reference file, read only the statement, solve it
in a new note made with `scripts/new_note.sh`, then run the checks. Set `authorship: user` in
that new note only if you wrote the solution yourself; `co` if you wrote it with help you can
name. The reference stays untouched, so the comparison is honest.

| # | Statement (what to solve, no hints) | Reference to compare after | Check |
|---|---|---|---|
| 1 | Precision, recall, F1 from a confusion matrix you build by hand; then show a feature selector fit before the split inflates a cross-validated score | [[vault/02_classical_ml/exercises/ex-05-metrics-cross-validation-and-leakage]] | the leakage gap is positive on pure noise |
| 2 | State and prove when K-fold CV is an unbiased estimate of a procedure, and why leakage breaks it | [[vault/02_classical_ml/proofs/cross-validation-estimates-and-leakage]] | a counterexample with numbers |
| 3 | AdamW and a cosine schedule from scratch, matching `torch.optim.AdamW` | [[vault/03_deep_learning/exercises/ex-03-adamw-and-schedules]] | max difference below 1e-6 |
| 4 | A training loop with gradient accumulation | [[vault/03_deep_learning/exercises/ex-04-training-loop-and-accumulation]] | accumulated gradient equals the large batch |
| 5 | Prove accumulation equals the large batch, and name the loss for which it does not | [[vault/03_deep_learning/proofs/gradient-accumulation-is-the-large-batch]] | the exception, with an example |
| 6 | Show why decoupled weight decay shrinks an unused weight at rate `lr * wd` | [[vault/03_deep_learning/proofs/weight-decay-and-the-cleanup-phase]] | closed form, then a numerical check |
| 7 | Byte-level BPE where `decode(encode(t)) == t` for any text | [[vault/04_nlp_and_transformers/exercises/ex-04-bpe-from-scratch]] | round trip on random bytes |
| 8 | Prove BPE is lossless and that merge order matters | [[vault/04_nlp_and_transformers/proofs/bpe-is-lossless-and-ordered]] | two orders, two outputs |
| 9 | Show RoPE depends only on the offset and a KV cache changes nothing | [[vault/04_nlp_and_transformers/proofs/attention-rope-and-the-cache]] | cached equals uncached logits |

Rows 1, 3, 4 and 7 are code, so they can start today. Rows 2, 5, 6, 8 and 9 are proofs; write
them on paper first. When a row is done, link your note from the skill in
[[vault/00_meta/02_skill-tree]] and let `make vault-check` decide whether it can turn `[x]`.

## The other skills still marked `[~]`

The nine rows above cover cross-validation, the training loop, AdamW, regularization, grokking
dynamics and BPE. These are the rest of the `[~]` entries in [[vault/00_meta/02_skill-tree]], each with
the smallest thing that would verify it. Create the note with `scripts/new_note.sh`.

| Skill | Your task (without looking) | Done when |
|---|---|---|
| SVM and margin | Derive the dual of the hard-margin SVM and say what a support vector is; then solve XOR with a kernel you choose | your kernel SVM classifies the four XOR points, and the derivation is written |
| Phase 4 gate: a circuit analysis | Take one trained model of Rung 1b and find which input of layer 2 carries the copy, with your own code | your table matches `results/copy_channels.json` for that seed |
| Naive Bayes | Implement multinomial Naive Bayes with Laplace smoothing in NumPy | its predictions equal `sklearn.naive_bayes.MultinomialNB` on a random count matrix |
| Scaling laws | State the Kaplan and Chinchilla compute-optimal allocations and derive the second from its loss form | the derivation is written, with one sentence on why the two disagree |
| Reproducibility harness | Add a seeded experiment of your own that writes a manifest through `run_seeds` and `ResultsManifest` | `make verify-claims` passes with your tagged number |
| `make reproduce` | Add the target that regenerates your experiment from a clean clone | the manifest records `git_dirty: false` |
| CI smoke tests | Write a shape and gradient test for your experiment | it fails when you break the model on purpose, and passes again when you restore it |

Two `[~]` entries are research items, checked on a deliverable and not on an exercise: the
induction head (no circuit is stable across seeds on the content task) and the SAE dashboard
(the dictionary still has dead features and the browsable artifact is descoped).

## Label the rest

Fifty-two other exercises and proofs have no `authorship` label. Git cannot say who wrote them,
so the labels are yours to give. Run `python scripts/authorship_table.py`: it lists each file with
its first commit and whether any commit that touched it carries a `Co-Authored-By` trailer. For each
one write `user`, `co` or `claude` in its front matter. When every file has a label, switch
`make vault-check` to `--require-authorship` (the `vault-check` target in the `Makefile`): from then on a
`[x]` skill needs one exercise or proof by `user` or `co`, and the skills that fail the rule go back
to `[~]` until you solve them. The check never assigns a label for you; see [[vault/00_meta/02_skill-tree]].

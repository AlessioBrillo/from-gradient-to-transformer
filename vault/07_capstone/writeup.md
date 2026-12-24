---
tags: [type/lesson, phase/7, capstone, writeup, state/consolidated]
created: 2026-10-11
updated: 2026-12-23
---

# What the capstone taught

The results are in [[portfolio/RESULTS]], the argument is in the paper (`portfolio/paper/main.tex`) and the
retractions are in [[portfolio/LEDGER]]. This page used to repeat all three, and that is how a wrong
sentence about frequency ablation survived here after its figure had changed. It now keeps only what I
would tell myself at the start. The full text is at tag `v3.7.0`.

- **The residual stream is the most useful abstraction.** Every layer reads from it and writes to it, so
  "what does this head do" becomes "what does it read, and who reads what it writes".
- **A head answers two questions.** QK decides where to look, OV decides what to copy. They are analysed
  separately and trained together.
- **Grokking is a competition.** A memorizing solution forms first; weight decay makes the generalizing
  circuit cheaper in the end.
- **A detector's threshold is a hypothesis.** So is the mechanism the detector assumes: on the content
  task the models copied perfectly with circuits my rule could not see.
- **Small scale is a choice.** A model you can retrain in an hour lets you ask whether a finding belongs to
  the task or to one initialization.
- **Forming a falsifiable question is harder than running the experiment.** Several of my pre-registered
  rules failed because the rule was wrong. Working the rule on published numbers first would have shown it.

## Links

- [[vault/07_capstone/README]] — the ladder and its rules
- [[vault/07_capstone/execution-log]] — what was run, with dates
- [[vault/07_capstone/_MOC]] — Phase 7 index

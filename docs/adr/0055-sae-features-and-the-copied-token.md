---
adr: 0055
title: Ask whether the dictionary features follow the token about to be copied
date: 2026-12-24
status: ACCEPTED
phase: 7
tags: [type/ledger, phase/7]
---

## Context

ADR-0049 asked whether the features of the 64-feature dictionary stand for the current token or the position. At
most 8% did. It did not try the label that this stream is there to carry: the final residual stream feeds the
unembedding, and the source model copies, so the obvious candidate is the token it is **about to write**. A
rule that lists the wrong labels reports "not nameable" in the same way as a rule that lists the wrong circuit.

**What can be said before the run.** The dictionary has 64 features, about 15 active at a time, and the vocabulary has
2048 tokens. A feature must therefore be active for hundreds of tokens on average. "One feature, one token" is
impossible here by counting, whatever the run says, so it is not a verdict.

## Decision

### Measure

Dictionaries, source models, held-out sequences and adjusted eta-squared as in ADR-0049, only at positions in the
second half of each sequence, where the next token can be predicted. A feature is **live** if it fires there. It
**follows** a label if that label explains at least half of its variance. Labels: the token to be copied, the current
token, the position.

### Verdict

**PASS** if on every source model at least half of the live features follow the token to be copied. Otherwise **FAIL**.

A PASS means that ADR-0049 failed because of its list of labels: the features do track something, the output. It does
**not** mean that a feature can be read as one token. A FAIL means that none of the three simple labels describes them.

### Reported without a verdict

The same shares for principal components; the shares for the other two labels at these positions; for each live
feature, the number of tokens that hold half of its total activation.

### Limits

Three models of one training run, one stream, one synthetic task. In this task the token to be copied is also the
token one period earlier, so the two readings cannot be separated.

## What would change this ADR

Nothing after the run. A correction is a new dated ADR that supersedes this one.

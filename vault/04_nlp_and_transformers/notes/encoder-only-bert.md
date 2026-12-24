---
title: "Encoder-Only Models (BERT) — The Deliberate Gap"
tags: [type/lesson, phase/4, state/consolidated]
created: 2026-10-11
---

## Encoder-Only Models (BERT) — The Deliberate Gap

## What it is

BERT (Devlin et al., 2019) is an encoder-only transformer trained with a
**masked language modelling** objective: corrupt random input tokens and
predict them. Because every position's prediction can attend to *both*
directions, it is not autoregressive.

## Why it exists as a note

It is a gap note. `vault/04_nlp_and_transformers/checklist.md` marks encoder-only
breadth as covered, but the honest description is *deliberately out of scope*,
recorded here so the checkbox is not mistaken for content.

## How it differs from what this repo builds

| | BERT (encoder-only) | This repo (`DecoderOnlyTransformer`) |
|---|---|---|
| Objective | Masked LM — fill in blanks | Next-token prediction |
| Attention | Bidirectional | Causal (masked) |
| Training signal | Only the masked positions (about 15%) | Every position, in parallel, thanks to the causal mask |
| Output use | Classification, NLI, embeddings | Generation + mechanistic analysis |
| Positional encoding | Learned absolute embeddings | RoPE, parameter-free |

Bidirectional attention lets every position see the answer's context on both sides, so "what does the model
predict next" is not a question BERT is trained to answer. The interpretability tools carry over: hooks,
patching and ablation work on an encoder too, since information still flows layer by layer.

## Why it is not needed here

The thesis of this repo is: *train a decoder-only transformer from scratch on an
algorithmic task where the ground-truth algorithm is known, then reverse-engineer
what it learned.* Three properties of that thesis each rule BERT out:

1. **The task must be algorithmic and fully specified.** `a + b mod P` and
   repeated-token induction are both synthetic, deterministic, and checkable.
   BERT's natural tasks are natural language.
2. **The mechanism must be extractable.** The Fourier decomposition in
   [[vault/04_nlp_and_transformers/notes/qk-ov-circuits]] works because a 1-layer
   model on P=113 has a low-dimensional, structured embedding. Bidirectional
   attention over natural text has no equivalent closed form.
3. **One architecture is enough.** The question here is about measurements, and a second architecture would
   double the instruments to validate without changing it.

## Where it would matter

For classification, retrieval embeddings or token labelling, where the whole input is available at once. The
descope is recorded in the Phase 5 checklist and in `vault/00_meta/02_skill-tree.md`.

## Links

- [[vault/04_nlp_and_transformers/notes/decoder-only-architecture]] — the architecture this note contrasts with
- [[vault/04_nlp_and_transformers/notes/self-and-multi-head-attention]] — where the causal mask acts
- [[vault/04_nlp_and_transformers/notes/bpe-tokenizer]] — the input side BERT shares with this repo
- [[portfolio/LEDGER]] — the Honesty Ledger, where descopes are recorded rather than hidden

## Open questions

- #question Would a bidirectional variant on the same repeated-token task make the induction circuit *easier* to isolate — more signal, or just less structure?

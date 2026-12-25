---
tags: [type/proof, phase/4, state/review]
authorship: claude
---

# Gate proof: a circuit analysis, end to end

> **Rewritten 2026-12-23 by the AI assistant, during an audit.** The earlier text presented an SAE step with
> three numbered "latents" and their meanings. No run in this repository produced them. It also called a
> function that does not exist (`model.act_patch`) and named the previous-token head L4H11 of GPT-2 small as
> an induction head. The old text is at tag `v3.7.0`. The proof below uses only things that were run; whether
> it still stands as the owner's gate proof is for the owner to decide, by redoing it.

## Claim

Starting from a trained model that copies repeated tokens, I can say which circuit does it and show it by
intervention.

## The steps, on this repository's own model

1. **Fix the behaviour.** On the variable-distance task the model answers above 99% of the copy queries, and the
   best fixed offset would answer about 16%. So it matches content.
2. **Look at attention, and do not stop there.** On two seeds of three, almost no attention falls on the token
   to copy. A pattern alone would have said "no circuit".
3. **List the ways the circuit could work.** A layer-2 head can use layer 1 through its query, key or value
   ([[vault/04_nlp_and_transformers/notes/qk-ov-circuits]]).
4. **Cut one input at a time.** Replace layer 1's output by its mean in one input only, and measure the copy
   accuracy.
5. **Read the result.** Two seeds need the key and the value and nothing else (a relay). One needs only the
   key.
6. **Check the instrument.** With nothing replaced, the split computation equals the model's own logits.
7. **Say what failed.** The rule written before the run allowed relays and pointers; the third circuit was
   neither, so the test is recorded as failed.

```bash
make reproduce-copy-channels
```

The numbers are on the [Rung 1 page](../../../portfolio/projects/rung-1-induction-heads/index.md).

## What I learned

- An attention pattern suggests a hypothesis; an intervention tests it.
- "The" circuit for a behaviour may be one of several, chosen by the initial weights.

## References
- Olsson et al., *In-context Learning and Induction Heads* (2022)
- Wang et al., *Interpretability in the Wild: a Circuit for IOI in GPT-2 Small* (2023)
- Bricken et al., *Towards Monosemanticity* (2023)
- Conmy et al., *Automated Circuit Discovery* (2023)

## See also
- [[vault/04_nlp_and_transformers/notes/induction-heads|Induction Heads]] — the concrete circuit this eight-step pipeline identifies end to end
- [[vault/04_nlp_and_transformers/notes/path-patching|Path Patching]] — Step 6's method for isolating one head-to-head edge out of the full patching result
- [[vault/05_llm_engineering/proofs/intervention-validity|Intervention Validity]] — the site / counterfactual / metric checks that decide whether the Step 5 patching numbers mean anything

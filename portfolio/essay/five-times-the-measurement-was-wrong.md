---
tags: [portfolio, essay, mechanistic-interpretability, metrics]
published: 2026-12-23
status: verified
---

# Five times the measurement was wrong and the model was fine

I train very small transformers and try to work out which algorithm they learned. Over six months I published
five conclusions that were false. In none of them had the model misbehaved. Each time the instrument was
wrong, and each time the output looked exactly like a finding.

## 1. The metric that added up noise

A network trained on addition modulo 113 is known to learn a neat trick: it writes numbers as a few waves and
adds angles. I counted how many waves held 99% of the total size of the signal, got 110 of 113, and
announced that my network had found some other, "dense" solution.

There are 113 bins, and every one holds a little noise. Add up a hundred small numbers and they win. The same
metric calls a hand-made signal with five waves and 1% noise dense too. Counting energy instead of size gives
about six waves. [Switch them off yourself](https://alessiobrillo.github.io/from-gradient-to-transformer/explorer/grokking.html).

**The check:** before measuring a model, measure something whose answer you know.

## 2. The test that agreed with the bug

To find heads that copy a repeated token, you look at where they attend. My detector looked one token back
instead of at the token after the previous occurrence. It found nothing, in every model, for months. I had a test: it
planted an artificial head and asked the detector to find it. I had planted the head at the same wrong
position.

**The check:** write the test from the definition of the thing, without looking at the code.

## 3. The rule that knew one mechanism

On a harder task the models copied almost perfectly, and my rule still said there was no circuit. It required a
head that looks at the right place. In two models no head did. The first layer had already carried the
token elsewhere, and the second read it there.

I found this by blocking one input of the second layer at a time. It showed two mechanisms in three models, and a
third in an older one. It also showed that the score I had called "K-composition" detected composition through the
*query*. I had predicted what the test would show, in writing, and the prediction failed too.

Then I trained thirty more. All of them copy. Seventeen relay the token, the others do it in five other ways, and my old
rule would have found a circuit in six.
<!-- manifest: results/circuit_census.json -->

**The check:** do not test for the circuit you expect. Cut every channel and see which ones matter.

## 4. The heads that did not matter

Three heads in GPT-2 are known to write the answer in a simple name-completion task. I removed them. Almost
nothing happened, so by my own rule they did not matter, and I wrote that the published circuit had not
reproduced.

Later heads notice the gap and fill it. Measured along its direct path, each of the three is at the top of 144.
About 86% of what they do is hidden by what comes after. The original paper says so: its authors removed the
same heads and saw a 5% drop. I had asked for 30%.

**The check:** a component whose removal changes nothing may still be doing the work. And try your threshold on the
published numbers before you run anything.

## 5. The seed that did not fix the model

Two commands with the same seed gave different results. The seed was set one line after the network had drawn its
random weights. It controlled the data and the order of the batches, and not the thing everyone assumes it
controls. After the fix, one published verdict changed.

**The check:** run the same command twice before you trust it.

## The sixth one

While preparing this piece I read my own paper next to its figures. One sentence said the opposite of the plot beside
it. It dated from mistake number 1: when that conclusion was reversed I had explained the old sentence in a new
way instead of measuring again. By then the project had automatic checks tying every table to its data, and all of
them were green. They do not read sentences.

I do not think small models are special here. They are just cheap enough to retrain, and simple enough that the right
answer is sometimes known. With a larger model all six would still be findings.

---

Every number is on the rung pages ([1](../projects/rung-1-induction-heads/index.md),
[2](../projects/rung-2-grokking/index.md), [7](../projects/rung-7-gpt2-small/index.md)), with the run that produced
it, and every correction is in the [Honesty Ledger](../LEDGER.md). The code and much of the prose were written with an AI
coding agent under my direction. If you reproduce something, or fail to,
[tell me](https://github.com/AlessioBrillo/from-gradient-to-transformer/issues/new?template=04_reproduction.yml).

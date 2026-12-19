---
title: "Rung 1: Induction Heads"
description: "Detect and verify induction heads in a 2-layer attention-only transformer using K-composition diagnostics"
tags: [induction-heads, mechanistic-interpretability, transformer, k-composition]
phase: 1
rung: 1
---

**Problem**: Detect and verify induction heads in a small 2-layer attention-only transformer trained on repeated random tokens. Induction heads implement the algorithm `[A][B]...[A] -> [B]` — they attend from the current token to its previous occurrence and copy the next token.

**Methodology**:
- Train 2-layer attention-only transformer on repeated random token sequences (Olsson et al. 2022)
- Identify induction heads via K-composition diagnostic (Nanda & Jacobsen 2023): L1 head composes with L0 duplicate-token head
- Verify causal role via head ablation and activation patching
- Track Step 1 (L0 duplicate mass) and Step 2 (K-composition) independently

**Key Result**:
<!-- manifest: results/exp1_induction_heads.json -->
Matched fixed-vs-fresh-batches comparison (800 epochs, identical config): fresh batches reach 53.5% val accuracy with no train/val gap, while the fixed reused dataset collapses to 0.46% val accuracy. The head counts this rung used to publish were **retracted** (2026-10-19): the detector measured the previous-token offset (`q-1`) instead of the copy offset (`q-(L-1)`), so "0/8 heads" was a statement about the detector. With the corrected detector the standard-scale run (GPU, 3 seeds, re-measured 2026-11-17 after a seeding fix) confirms **3 heads per seed**, all in the first layer, with a copy-offset mass of 0.81 and a K-composition of 0.08; the dissociation probe puts the copy on the fixed offset (period mass 0.81 vs content mass 0.03), so these are **prefix-copying heads**, not induction heads.

On the **content-based** task (the one that removes the positional shortcut; issue #200, GPU run 2026-11-09, repeated 2026-11-17 after the seeding fix) both verdicts are now **NEGATIVE on all three seeds**:

| | Pre-registered (training run alone) | Causal addendum (+ the path-patching cascade) |
|---|---|---|
| Seeds 0, 1, 2 | NEGATIVE, NEGATIVE, NEGATIVE | NEGATIVE, NEGATIVE, NEGATIVE |
| Run | **NEGATIVE** | **NEGATIVE** |

Before the fix the pre-registered run verdict was PARTIAL (seed 0 PARTIAL) and the addendum made seed 0 POSITIVE; the first run is kept as `results/induction_content_pre_seedfix.json`. The mechanism report (secondary by construction) says what is going on: the copy is **content-based on 3/3 seeds** (0.9968–0.9997, against a 0.155–0.165 fixed-offset baseline), but the circuit is **one head on one seed** (single-head ablation drop 0.9469) and **a distributed group on the other two** (group ablation 0.9938 and 0.9940, best single head 0.8903 and 0.0275). The per-head rule confirms no head on any seed. The corrected detector reports the induction mass with the previous-token mass as a control.
<!-- manifest: results/induction_content.json -->
<!-- manifest: results/exp4_content.json -->

**The same question on a model trained on text** (Rung 1c, [ADR-0037](../../../docs/adr/0037-pythia-induction-formation.md)): in Pythia-70m a head (L3H6) goes from no induction attention at step 512 to a mass of 0.951 at step 1000, and keeps 0.924 when the repeat distance varies. Both pre-registered verdicts pass on three sequence seeds; it is one training run. The head is also **causally used** ([ADR-0039](../../../docs/adr/0039-pythia-induction-head-ablation.md)): mean-ablating it removes 61% of the in-context gain at step 1000 and 13% at the end of training (head L3H1), both above 20 random heads. Reproduce with `make reproduce-pythia` and `make reproduce-pythia-ablation`.
<!-- manifest: results/pythia_formation.json -->
<!-- manifest: results/pythia_ablation.json -->

**Figure**:
![Training and validation curves for the fixed-batches and fresh-batches runs, with a training-loss bump after convergence](../../figures/exp1_training_bump.png) <!-- manifest: results/exp1_induction_heads.json -->

*Fixed vs fresh batches: the fresh-batches model generalizes, while the fixed-batches model memorizes the training set. The bump in the loss is in the logged history, not an evaluation artifact.*

**Reproduce**: `uv run python -m src.experiments.exp1_induction_heads --quick` (smoke test) or `--standard` for the emergence-boundary run.

**Limitations**:
- Standard scale (d_model=64) may not reflect larger model dynamics
- Fresh-batches training prevents memorization but may slow induction emergence
- The head counts are retracted (2026-10-19); a detected head is called a *prefix-copying head* until the dissociation probe says the copy is content-based
- On a periodic task, copying by content and copying by a fixed offset are the same function — the probe is the only measurement that separates them
- On the content-based task the per-head confirmation fires on 0/3 seeds (it fired on 1/3 before the seeding fix), so this rung does **not** claim a content-based induction head; it claims a content-based *copy* whose circuit is not stable across seeds

**Links**:
- [RESULTS](../../RESULTS.md) — per-rung numbers; [LEDGER](../../LEDGER.md) — the audits
- [research-plan](../../../07_capstone/research-plan.md) — where this rung sits in the experiment ladder
- [induction-heads](../../../04_nlp_and_transformers/notes/induction-heads.md) — my full fixed-vs-fresh writeup

**Next Steps**:
- Explain the carrier: test the two-stage hypothesis (layer 0 writes *where*, layer 1 reads *what*) against the measured per-seed K-composition scores of 0.041, 0.035 and 0.131 <!-- manifest: results/induction_content.json -->
- Run the SAE on the content-task checkpoint (a circuit that copies by content is a real target for dictionary learning)

## Rung 1 — Prefix-Copying Heads (Fallback Flagship — the detector was wrong; a head does form, and it is positional)

<!-- manifest: results/exp1_induction_heads.json -->

**Question**: Do induction heads emerge in a 2-layer attention-only transformer trained on repeated tokens? Can we detect, verify, and ablate them causally?

**Status**: [x] **A head forms at standard scale — and it is a *prefix-copying* head, not an induction head.** The detector that reported "0 / N heads" was measuring the previous-token offset (see the Honesty Ledger's 2026-10-19 entry); with the corrected detector the standard-scale run confirms **3 heads per seed** with a copy-offset mass of **0.81** at the final checkpoint (0.95 at epoch 100), and the causal interventions land: ablating the confirmed head costs **59%** of the logit difference and path patching attributes **71%** of its direct effect on the logits to that head.
But the **dissociation probe** shows the copy follows the *fixed offset* (`q-(L-1)`), not the previous occurrence of the same token (period mass 0.81 vs content mass 0.03, 3/3 seeds), and the K-composition between layers stays at **0.08** — so there is **no two-step circuit**. The task is perfectly periodic, which makes "copy by content" and "copy by offset" the same function in-distribution; the model found the cheaper one. See [ADR-0032](../../../docs/adr/0032-induction-detector-and-the-positional-shortcut.md).

### Standard scale, GPU, 3 seeds (the measurement that replaces the retracted counts)

<!-- manifest: results/induction_standard.json -->
<!-- manifest: results/induction_standard_emergence.json -->
<!-- manifest: results/exp4_standard.json -->

| Metric | Emergence run (early stop) | Full budget (3000 epochs) | Rung 4 on the same checkpoint |
|--------|--------------------------|----------------------------|--------------------------------|
| Manifest | `induction_standard_emergence.json` | `induction_standard.json` | `exp4_standard.json` |
| Device / wall clock | CUDA, 393 s | CUDA, 3 h 07 min | CPU re-analysis of the GPU checkpoint (epoch 3000) |
| Budget | stopped at the confirmation (epoch 100, two consecutive checks) | 3000 epochs = 384k optimizer steps/seed | — |
| **Confirmed heads (per seed)** | **3, 3, 4** | **3, 3, 3** | 3, 3, 3 |
| … in the first layer | 3, 3, 4 | 3, 3, 3 | 3, 3, 3 |
| … above the first layer (mechanism confirmed) | **0** | **0** | — |
| Peak induction mass (copy offset `q-(L-1)`) | **0.949 ± 0.019** | **0.808 ± 0.070** | — |
| Previous-token mass (control, `q-1`) | 0.027 ± 0.008 | 0.047 ± 0.025 | — |
| K-composition score (L→L) | 0.066 ± 0.016 | 0.083 ± 0.034 | — |
| L0 duplicate-token mass | 0.018 ± 0.006 | 0.198 ± 0.113 | — |
| Final val accuracy | 0.5082 ± 0.0000 | 0.5082 ± 0.0001 | 0.5083 ± 0.0005 |
| **Head ablation — accuracy drop** (exp1, on its own model) | 0.018 ± 0.012 | 0.081 ± 0.011 | — |
| **Head ablation — logit-diff drop** (exp4, same checkpoint) | — | — | **0.5895 ± 0.1405** |
| **Path-patching effect** (direct effect on logits) | not run | not run | **0.7052 ± 0.0411** |
| Activation-patching recovery (layer/position) | not run | not run | 0.0834 ± 0.0002 |
| Dissociation probe — content mass | 0.030 ± 0.001 | 0.031 ± 0.000 | 0.0310 ± 0.0002 |
| Dissociation probe — period mass | 0.948 ± 0.019 | 0.809 ± 0.070 | 0.8096 ± 0.0694 |
| **Copy is content-based?** | **no (3/3 seeds)** | **no (3/3 seeds)** | **no (3/3 seeds)** |

**Re-measured after the seeding fix (2026-11-17).** Everything in this table was measured twice: the
first time on 2026-10-20, with the model constructed before it was seeded, and again on 2026-11-17
from the tag `v2.0.0-rc1` with the model seeded first (GPU for the training runs, CPU for the Rung 4
cascade). The first set is kept, unedited, as `results/induction_standard_pre_seedfix.json`,
`results/induction_standard_emergence_pre_seedfix.json` and `results/exp4_standard_pre_seedfix.json`.
**The qualitative result did not move**: heads form early, all in the first layer, with no two-step
circuit, and the dissociation probe puts the copy on the fixed offset on every seed. The numbers
moved within the seed spread, and two moved enough to name: the head count is now 3 on every seed
(it was 3, 2, 3), and Rung 4's head-ablation effect rose from 0.4445 ± 0.0425 to 0.5895 ± 0.1405 while its path-patching
effect fell from 0.8215 ± 0.1255 to 0.7052 ± 0.0411. Those two intervention numbers
are the ones a reader should treat as having a wide, seed-dependent error bar: they changed by more
than their own previous standard deviations when only the initial weights changed.

Reading the table:

- **The retracted "0 / 8" really was a detector artifact.** At standard scale the
  model forms heads within 50 epochs (the emergence run stops at epoch 100 after
  two consecutive confirmations), with a copy-offset mass of 0.95 against the
  0.3 threshold, while the previous-token control stays at 0.03–0.05.
- **They are not the two-step circuit.** Every confirmed head is in the *first*
  layer, where the detector can only confirm it on the mass (there is no earlier
  layer to compose with). The K-composition between layers is 0.07–0.08, far
  below the 0.4 confirmation bar, and the L0 duplicate-token mass — the head
  that is supposed to find the previous occurrence — stays at 0.02 (early) and
  0.20 (full budget) against a copy-offset mass of 0.95 (early).
- **The causal interventions land, and they are the first end-to-end path-patching
  result in this repository.** On the same checkpoint (epoch 3000), ablating the
  confirmed head costs **0.59** of the answer-minus-counterfactual logit
  difference, and path patching — which isolates the head's *direct* contribution
  to the logits — attributes **0.71** of it to that head. The head is the circuit
  for this task. (The smaller accuracy drops in the first two columns are exp1's
  own ablation, measured as validation *accuracy*: the copy only buys accuracy
  on the second half of the sequence, so a 0.02–0.08 accuracy drop and a 0.59
  logit-difference drop are the same intervention measured on two scales.)
- **But it is a positional copy.** The dissociation probe (a batch whose second
  half is a *permuted* copy of the prefix, so the content target and the fixed
  offset point at different keys) puts the model's mass on the **position**
  target (0.81) and not on the content target (0.03) on 3/3 seeds, in both runs
  and in the Rung 4 re-analysis. On a perfectly periodic sequence the previous
  occurrence of the current token is *always* at `q-L`, so "copy from the
  previous occurrence of the same token" and "copy from the fixed offset" are
  the same function on this task — and the model took the shortcut.
- **The accuracy plateau (0.508) is the same plateau the capstone measured**
  (induction accuracy 0.5034 in the joint run): the model copies the periodic
  continuation, which is exactly right on the second half of the sequence and
  unpredictable on the first.

**What this does not claim**: that the model implements Olsson-style content-based
induction. It does not, on this task. The content-based claim is not testable
here — it needs a task with repeats at *varying* distances.

### The content-based task (issue #200) — run complete, both verdicts NEGATIVE

The task that *does* contain the question was specified and frozen before its
GPU run; the run and its verdicts follow the specification below. The short
version of the specification:

| | |
|---|---|
| **The task** | A key of 36 distinct tokens; four verbatim copy blocks of five, with the source windows **and** the block positions resampled per sequence, so the distance between a token and its previous occurrence changes from block to block. Every token appears at most twice (the task is well posed), the filler is distinct and unpredictable, and the copy queries are derived **from the tokens alone** — the detector never has to trust the generator. |
| **Why it separates the mechanisms** | The best *single fixed offset* explains **17.6%** of the copy queries (measured on the data before the run). A content-matching head can reach 100%. That gap is the claim, and it is a property of the data, not an assumption. |
| **The verdict** | Seven pre-registered criteria (the **confirmed head's** content mass ≥ 0.30, that mass above the best fixed offset by ≥ 0.10, copy accuracy ≥ 0.60, non-modal-distance accuracy ≥ 0.50, copy accuracy above the fixed-offset baseline by ≥ 0.20, ablation drop ≥ 0.10, path-patching effect ≥ 0.20), computed **by code** — `src/experiments/content_verdict.py`, which joins the exp1 and exp4 manifests per seed (`make content-verdict`). The criteria and their thresholds are frozen; a criterion whose measurement is missing is reported `NOT MEASURED` — never a fabricated zero — and a run whose manifest does not carry it gets the status `INCOMPLETE` and **no verdict**. |
| **The mechanism report** | A *secondary* report, always produced, that describes the circuit rather than deciding the verdict: the aggregate content mass and its concentration, the **group ablation** (the drop in copy accuracy when the whole candidate group is removed) next to the single-head ablations, and the first-order **logit attribution** of every head to the content-vs-position contrast. The candidate group is fixed by a rule that reads the data and the attention masses and never the outcome. When it finds a distributed circuit it says so, with the exp4 group path-patch effect, and labels the finding **secondary**. |
| **The budget** | 3 seeds × 3000 epochs = 384k optimizer steps per seed, GPU. A negative at that budget is a negative: the budget is not extended after the fact, and no seed is dropped. |
| **The amendments** | Vocabulary 2048 → 256 (`--content-standard`), minimal-pair counterfactuals, audit fixes for chance level and attribution shares (2026-10-25), confirmed-head mass criteria, provenance checks, recovery manifests, and distributed secondary circuit reporting (2026-11-01). See the pre-registration addenda for details. |
| **Where it is** | [ADR-0033](../../../docs/adr/0033-content-based-induction-task.md), the [pre-registration](../../../07_capstone/notes/variable-distance-induction-preregistration.md) (with its four addenda), the notebook `notebooks/kaggle_induction_content.ipynb` (`make remote-run-induction-content`). |

<!-- manifest: results/induction_content_derisk_fixed.json -->
<!-- manifest: results/induction_content_derisk_standard.json -->
<!-- manifest: results/exp4_content.json -->

**Status: [x] run complete and re-run — both verdicts NEGATIVE.** The run was first
executed 2026-11-09 (3 seeds × 3000 epochs, pinned at ref `v1.1.0-rc2`, commit `88147ee`). It was
**executed again on 2026-11-17, after the seeding fix** (the model is now seeded before it is
constructed, 2026-11-16), on GPU, from the immutable tag
`v2.0.0-rc1` (commit `191cde3`, clean tree, 6 h 27 min): `results/induction_content.json`. The
causal cascade was re-run on CPU on those checkpoints (`results/exp4_content.json`). The 2026-11-09
manifests are kept, unedited, as `results/induction_content_pre_seedfix.json` and
`results/exp4_content_pre_seedfix.json`: they are the record of what the old code measured and
of the verdict that was published until now. No threshold, budget or decision rule changed.

<!-- manifest: results/induction_content.json -->
<!-- manifest: results/exp4_content.json -->

| Verdict | Instrument | Seed 0 | Seed 1 | Seed 2 | Run |
|---|---|---|---|---|---|
| **Pre-registered** | the training run alone; criterion 7 was not part of it | NEGATIVE | NEGATIVE | NEGATIVE | **NEGATIVE** |
| **Causal addendum** | the same run plus the cascade | NEGATIVE | NEGATIVE | NEGATIVE | **NEGATIVE** |

Before the seeding fix the pre-registered verdict was PARTIAL (seed 0 PARTIAL, seeds 1 and 2
NEGATIVE) and the addendum made seed 0 POSITIVE while the run stayed NEGATIVE by the majority
rule. With the model seeded before construction, **no seed confirms a head**: the frozen per-head
rule asks for a head whose own attention mass on the content key is at least 0.30 *and* whose
layer composes with an earlier one at K-composition at least 0.40, and the largest K-composition
on any seed is 0.1311.

Per-seed detail of the pre-registered verdict:

| Seed | Verdict | Confirmed heads | Copy acc. | Non-modal acc. | Beats fixed offset | Content mass (confirmed head) | Ablation drop | Path patching (addendum) |
|------|---------|-----------------|-----------|----------------|-------------------|------------------------------|---------------|------------------------|
| 0 | NEGATIVE | 0 | 0.9968 | 0.9962 | 0.8322 | NOT MEASURED | NOT MEASURED | NOT MEASURED |
| 1 | NEGATIVE | 0 | 0.9997 | 0.9996 | 0.8447 | NOT MEASURED | NOT MEASURED | NOT MEASURED |
| 2 | NEGATIVE | 0 | 0.9995 | 0.9995 | 0.8410 | NOT MEASURED | NOT MEASURED | NOT MEASURED |

**Decision:** per the pre-registration, the verdicts are reported as they come out. No seed was
dropped and the budget was not extended. The missing measurements (content mass and ablation of
a *confirmed* head) are reported as not measured, never as zeros.

### The secondary mechanism report — what the run actually shows

The mechanism report is *secondary* by construction (the seven criteria decide; the report
explains). It carries the strongest numbers the run produced:

| Measurement (from `results/induction_content.json`) | Seed 0 | Seed 1 | Seed 2 |
|---|---|---|---|
| Copy accuracy on the copy queries | 0.9968 | 0.9997 | 0.9995 |
| Copy accuracy on the **non-modal** distance group | 0.9962 | 0.9996 | 0.9995 |
| Best single fixed offset (the positional baseline) | 0.1646 | 0.1550 | 0.1584 |
| Aggregate content mass (vs chance) | 0.5236 (3.2×) | 0.2124 (1.3×) | 2.3590 (14.4×) |
| Peak content mass of any single head | 0.1137 | 0.0673 | 0.8629 |
| **Group ablation drop** (candidate group removed) | 0.9938 | 0.9469 | 0.9940 |
| **Largest single-head ablation drop** | 0.8903 | 0.9469 | 0.0275 |
| Exploratory group ablation (top-80% mass group) | 0.9943 | 0.9963 | 0.9940 |
| K-composition score (the per-head confirmation bar is 0.40) | 0.0407 | 0.0347 | 0.1311 |
| Logit attribution: positive share on the content-vs-position contrast | 0.9825 | 0.9970 | 0.9827 |

**What this says, stated as sharply as the evidence allows.** On **all three seeds** the model
copies by *content*: the copy queries are answered at 0.9968–0.9997
while the best single fixed offset explains only 15.5–16.5% of them, and the logit attribution
favours the content answer on 98.3–99.7% of the queries. What differs between seeds is the
**shape of the circuit**:

- seed 1: **one head carries the copy** (single-head ablation drop 0.9469), but its own content mass is 0.0673;
- seed 0: a group of 6 candidate heads; removing the group removes 0.9938 of the copy accuracy, the best single head 0.8903;
- seed 2: a group of 3 heads, one with content mass 0.8629 — the strongest content attention this task has produced — yet removing it alone costs only 0.0275, while the group removes 0.9940.

**What the seeding fix taught about this result.** Before the fix the same experiment reported
"one head carries the copy on 3/3 seeds" and a per-head confirmation on 1/3. After it, the
behaviour is the same (content-based, 3/3) and the *causal structure* is not: a single head on one
seed, a distributed group on the other two, and no confirmation on any. A description of "the"
circuit on this task was a description of one initialization. The verdict is therefore not a
statement that the model lacks an induction mechanism, nor that it has one: it is that **the
frozen per-head instrument does not confirm one on any seed, and the circuit is not stable across
seeds**. The word "induction head" is not used for this task.

The open question narrows to a measurable one: **what do the distributed groups compute?** The
candidate explanation (a two-stage circuit in which the first layer writes *where* the previous
occurrence is and the second layer reads *what* follows it) is not tested, and K-composition cannot
see it, because it assumes the first layer's argmax *is* the previous occurrence, which on this
task it need not be. That is the next experiment, not a conclusion.

### Quick scale (the historical scale, for continuity)

| Metric | Tiny multi-seed (3 seeds, confirmed 2026-08-02) |
|--------|-------|
| Layers / Heads | 2 / 4 |
| d_model | 24 |
| Epochs | 150 |
| Train samples | 256 (resampled every epoch, `--fresh-batches`) |
| Val accuracy | 0.0058 ± 0.0024 (n=3) |
| Peak previous-token mass (control, `q-1`) | 0.095 ± 0.004 (n=3) |
| Induction-detector heads (>0.3 threshold) | 0.67 ± 0.94 per seed (corrected detector, re-measured 2026-11-17; the 2026-08-02 count was **retracted**, see the 2026-10-19 entry) |

### Fixed-vs-fresh-batches, matched 3-seed comparison

(see
[induction-heads](../../../04_nlp_and_transformers/notes/induction-heads.md) for the full writeup).
Identical config except the batch regime; both arms run the same seeds
(0, 1, 2), so the difference is attributable to the regime alone. Regenerate with
`make reproduce-induction-batches` (each arm: `vocab_size=256, seq_len=16,
d_model=24, n_layers=2, n_heads=4, epochs=800, lr=1e-3, weight_decay=0.1,
batch_size=32, num_train=256`).

<!-- manifest: results/exp1_induction_fixed_batches.json -->
<!-- manifest: results/exp1_induction_fresh_batches.json -->

| | Fixed (reused every epoch) | Fresh (resampled every epoch) |
|---|---|---|
| Final val accuracy | **0.46% ± 0.03%** (n=3) | **53.52% ± 0.01%** (n=3) |
| Peak copy-offset mass (`q-(L-1)`) | 0.175 ± 0.016 | 0.985 ± 0.005 |
| Peak previous-token mass (control, `q-1`) | 0.115 ± 0.026 | 0.160 ± 0.053 |
| Induction-detector heads (>0.3 threshold, per seed) | 0 | 4 |
| K-composition score | 0.144 ± 0.009 | 0.149 ± 0.007 |

Both arms are far apart in accuracy — two orders of magnitude, in the same
direction as the original prose-only claim — and, measured with the corrected
detector (2026-11-17, after the seeding fix), they now also differ in mechanism:
the fixed-batches arm forms **no** copy head (copy-offset mass below the 0.3
threshold), while the fresh-batches arm forms four per seed at a copy-offset
mass near 1.

**These numbers replace the prose-only "0.05% vs 52.2%" that appeared in nine
documents with no manifest behind it anywhere in `results/`.** The direction and
the conclusion are unchanged; the values are not. The first manifest-backed values
(2026-10-12) were 0.45% against 53.53%; after the seeding fix both arms were
re-measured (2026-11-17), and the accuracy gap did not move (kept as
`results/exp1_induction_fixed_batches_pre_seedfix.json` and
`results/exp1_induction_fresh_batches_pre_seedfix.json`). See the Honesty Ledger's
2026-10-11 entry.

> **2026-10-19 — the head counts in this section are retracted.** The detector
> behind the "0 / 8" rows measured the previous-token offset (`q → q-1`) and
> called it the induction signature; the copy offset on this task is
> `q → q-L+1`. The rows above are kept (with the old metric relabelled) because
> the *accuracy* comparison they support is unaffected, but the head-count
> annotation is not a measurement. The corrected detector
> (`src/experiments/induction_detection.py`) reports the induction mass, the
> previous-token control, the duplicate mass and the K-composition score, and
> the standard-scale run that will produce the corrected numbers is issue #169.
>
> *The 2026-10-12 manifests recorded the previous-token mass under the old key
> `peak_diag1_mass`; the re-measured ones use `peak_prev_token_mass` and add the
> copy-offset mass and the corrected head counts, so the "RETRACTED" annotation
> that stood in this table is replaced by measurements.*

**Features**: attention entropy tracking, the induction signal on the copy offset plotted
(metric scale consistent with the detection threshold) with the previous-token mass as a
control, W&B logging (`--wandb`), model saving
(`--save-model`), loss bump detection, 2×2 training curves plot, `--fresh-batches` (resample
per epoch), `--detect-every` / `--stop-on-confirmed` (detection cadence and early stop) and
`--seeds` (multi-seed manifest) added 2026-08-02; the detector and the content-vs-position
dissociation probe added 2026-10-19.

**Reference**: Olsson et al., "In-context Learning and Induction Heads," Transformer Circuits Thread (Anthropic), 2022.

**Figures**: `portfolio/figures/exp1_training_bump.png` — regenerated 2026-10-20 with the corrected detector: the fourth panel is now the **copy-offset** induction mass with the previous-token mass as a control (the old figure plotted the previous-token mass under the label "diag+1"). Quick scale (2L/4H, d_model 24, 150 epochs, fresh batches, seed 0), the configuration the `figures` target pins.

## Rung 1c — Induction-head formation in Pythia-70m (pre-registered, ADR-0037; both verdicts PASS)

<!-- manifest: results/pythia_formation.json -->

**Question**: during the training of a model on text, when does an induction head appear, and does
it match by content from the start? Twenty checkpoints of `pythia-70m-deduped`, three sequence
seeds, criteria frozen in [ADR-0037](../../../docs/adr/0037-pythia-induction-formation.md).

| Training step | Mass, fixed distance | Mass, variable distance (same head) | In-context gain (nats) |
|---|---|---|---|
| 512 | 0.020 | 0.032 | 0.03 |
| 1000 | 0.951 | 0.924 | 9.55 |
| 16000 | 0.906 | 0.676 | 11.38 |
| 143000 | 0.843 | 0.827 | 9.60 |

**Formation PASS**: the first checkpoint with a head above 0.3 is step 1000, where the in-context
gain also makes its largest jump. **Content-based PASS**: at that checkpoint the same head keeps
more than half of its mass when the repeat distance varies.

**The head is causally used** (ADR-0039, run 2026-12-10, both verdicts **PASS**)
<!-- manifest: results/pythia_ablation.json -->

Mean-ablating the one head, three sequence seeds, against 20 random single heads:

| Training step | Head | In-context gain (nats) | Gain, head mean-ablated | Fall, mean ablation | Fall, zero ablation | Random heads, 95th percentile | ADR-0039 |
|---|---|---|---|---|---|---|---|
| 1000 | L3H6 | 9.552 | 3.682 | 0.6145 | 0.6276 | 0.0114 | **PASS** |
| 143000 | L3H1 | 9.595 | 8.383 | 0.1262 | 0.1959 | 0.0806 | **PASS** |

At step 1000 one head carries most of the in-context gain: removing it takes away 61%. At the end
of training the same removal takes away 13%, above the 10% threshold and above the random heads,
but by a narrower margin: the job is shared by more heads. One training run; a pass says this head
is used, not that it is the only one.

**Limits**: one training run, and no hand-written port of the architecture (Hugging Face
reference). See the [Ledger](../../LEDGER.md) entries of 2026-12-08 and 2026-12-10.

![Pythia-70m formation](../../figures/exp8_pythia_formation.png) <!-- manifest: results/pythia_formation.json -->

**Reproduce**: `make reproduce-pythia`, then `make reproduce-pythia-ablation` (or the Kaggle notebook,
`make remote-run-pythia-ablation`)

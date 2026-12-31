---
tags: [log]
---

# Journal

One line per milestone, in order. The record of *what is true* is [[portfolio/RESULTS]] (per-rung
status) and [[portfolio/LEDGER|the Honesty Ledger]] (audits and retractions). The day-by-day log of the
first four months (3,600 lines) is frozen in `archive/process/03_progress-log.md` at tag `v3.5.0`; it is history, not status.

| Date | Milestone |
|---|---|
| 2026-06-04 | Vault scaffolded: seven learning phases, templates, CI skeleton |
| 2026-06 to 08 | Phases 1 to 6 written: notes, exercises and proofs; the first experiments (induction heads, grokking, superposition) |
| 2026-08-02 | Intervention-validity audit: patch site and metric fixed, first multi-seed manifests |
| 2026-08-11 | Rung 2 first reads NO-GROK (later shown to be a metric artifact) |
| 2026-10-08 | Integrity pass: a paper section written ahead of its data is removed; micro-phase process closed (ADR-0031) |
| 2026-10-10 | `v1.0.0` |
| 2026-10-14 | Rung 2 reversed: the sparse Fourier circuit **was** there, the L1-mass metric called it dense |
| 2026-10-15 | Capstone 3 seeds x 20k steps recorded: joint model stays dense |
| 2026-10-19 | Induction detector found to measure the previous-token offset; every "0 / N heads" retracted |
| 2026-10-20 | Rung 1 standard-scale run: a head forms, and it is a prefix-copying head; cascade runs on its checkpoint |
| 2026-11-04 | Content-task instrumentation finalized and pre-registered (ADR-0033) |
| 2026-11-10 | `v1.1.0` |
| 2026-11-12 | Audit: the run seed did not pin the initial weights |
| 2026-11-17 | Re-runs after the seeding fix; both content-task verdicts NEGATIVE on 3/3 seeds |
| 2026-11-19 | `v2.0.0`: Rung 7 (GPT-2 small, ADR-0034) added, four of five stages pass |
| 2026-11-20 | Issue #168 (phase-diagram sweep) descoped; Woodpecker made the only CI gate |
| 2026-11-21 | ADR-0035 run recorded on GPT-2 small: stages 6 and 7 fail, stage 8 passes |
| 2026-12-06 | `v3.0.0` tagged; `claimcheck` archived and folded back into this repository |
| 2026-12-06 | Fourteenth audit: the record contradicted itself; one authorship rule, one source for rung status; ADR-0036 pre-registered |
| 2026-12-07 | ADR-0036 run: a 64-feature SAE dictionary passes, 128 and 256 fail (one seed) |
| 2026-12-07 | `v3.1.0` |
| 2026-12-08 | ADR-0037 run: an induction head forms in Pythia-70m between steps 512 and 1000 |
| 2026-12-08 | ADR-0038 run: the SAE sweep verdicts hold on three seeds |
| 2026-12-08 | `v3.2.0` |
| 2026-12-10 | ADR-0039 run on Kaggle: the Pythia-70m induction head is causally used at both checkpoints |
| 2026-12-11 | `v3.3.0` |
| 2026-12-11 | ADR-0041 run: the 64-feature SAE pass holds on two of three source models and fails on the third |
| 2026-12-11 | Fifteenth audit: the paper, writeup and model card behind the experiments; ADR-0040 run: attribution patching ranks GPT-2's heads like exact patching |
| 2026-12-11 | `v3.4.0` |
| 2026-12-12 | `v3.4.1`: results cards on the site, the Rung 6 figure, and the last passages that called attribution patching unimplemented |
| 2026-12-12 | Sixteenth audit (lock drift, a pentagon number without a manifest, typing not enforced); ADR-0042 explains L9H6; ADR-0043: resampling rescues the 64-feature SAE |
| 2026-12-13 | `v3.5.0` |
| 2026-12-21 | `v3.6.0`: one generated status table, RESULTS from 1057 to 100 lines, 124 archive files moved to a tag, three guides; ADR-0044 to 0047 run and recorded, two of them negative |
| 2026-12-22 | `v3.7.0`: seed brackets labelled, Makefile and README trimmed, `GPU_BRANCH` required, research plan folded into the capstone README; ADR-0048: self-repair passes with the sign fixed on unseen seeds; ADR-0049 pre-registered, run pending |
| 2026-12-23 | Seventeenth audit: the paper contradicted its own figure, the composition score was misnamed, the bibliography had wrong authors. ADR-0051: three circuits for one copy. ADR-0050: with weight decay 1.0 the capstone learns both tasks. ADR-0049 fails: dictionary features are faithful, not nameable. README, rung pages and paper rewritten around how measurements fail |
| 2026-12-24 | `v4.0.0`: a census of thirty models (ADR-0052) shows that no single circuit does the copying; ADR-0053 to 0055; the vault moves under `vault/`, documents merged, notes reviewed, a notebook that breaks four instruments, a workshop draft |
| 2026-12-28 | `v4.1.0`: exercises and proofs reviewed, the ledger split into summary and entries, the census weights published so that anyone can repeat its measurement, a page that cuts the wires of the thirty models |
| 2026-12-29 | `v5.0.0`: what decides the circuit (ADR-0056: the initial weights bias it, no data stream does alone) and what moves it (ADR-0057: weight decay, which also decides what forms); weights published, workshop draft extended |
| 2026-12-31 | `v5.1.0`: weight decay removed from circuits that had formed changes nothing (ADR-0058, FAIL), which narrows what `v5.0.0` said; two files of weights accepted by hash after a clean run repeated them (ADR-0059) |

New entries go at the bottom of the table, one line each, only for something a reader of the
repository would want to find.

# Architecture decision records

| ADR | Topic |
|-----|-------|
| 0001-0030 | Process ledgers, one per micro-phase. Archived in [`archive/process/adr/`](https://github.com/AlessioBrillo/from-gradient-to-transformer/tree/v3.5.0/archive/process/adr/) |
| [0031](0031-closure.md) | **Process frozen**; v1.0 tracked in GitHub Issues |
| [0032](0032-induction-detector-and-the-positional-shortcut.md) | The induction detector measured the wrong offset; the repeated-token task admits a positional shortcut |
| [0033](0033-content-based-induction-task.md) | The induction claim needs a task without the fixed-offset shortcut |
| [0034](0034-gpt2-small-real-model-test.md) | Test the hand-written instrumentation on GPT-2 small, with the criteria frozen first |
| [0035](0035-gpt2-mean-ablation-and-direct-path-patching.md) | Re-ask the two failed GPT-2 stages with mean ablation, and measure the direct path of the name movers |
| [0036](0036-sae-dictionary-size-sweep.md) | Ask whether a smaller dictionary removes the dead features of the Rung 5 sparse autoencoder |
| [0037](0037-pythia-induction-formation.md) | Ask when induction heads form in Pythia-70m and whether they match by content |
| [0038](0038-sae-sweep-seeds.md) | Repeat the ADR-0036 sweep with two more SAE seeds |
| [0039](0039-pythia-induction-head-ablation.md) | Ask whether the Pythia-70m induction head is causally used |
| [0040](0040-gpt2-attribution-patching.md) | Rung 6: does attribution patching rank GPT-2's heads the way activation patching does? |
| [0041](0041-sae-sweep-checkpoints.md) | Repeat the ADR-0036 dictionary-size sweep on two more source checkpoints |
| [0042](0042-gpt2-l9h6-direct-vs-indirect.md) | Rung 6: why L9H6 is a name mover by direct path and not by full patching |
| [0043](0043-sae-dead-feature-resampling.md) | Rung 5: does resampling dead features rescue the 64-feature dictionary on source model 1? |
| [0044](0044-grokking-restricted-excluded-loss.md) | Rung 2: does the Fourier circuit form before validation accuracy jumps? |
| [0045](0045-sae-loss-recovered-and-pca-baseline.md) | Rung 5: does the SAE reconstruction preserve behaviour, and does it beat PCA? |
| [0046](0046-gpt2-name-mover-self-repair.md) | Rung 7: is the name movers' direct effect compensated downstream? |
| [0047](0047-capstone-memorizes-or-never-fits.md) | Capstone: does the joint model memorize modular addition or never fit it? |
| [0048](0048-selfrepair-corrected-statistic.md) | Rung 7: repeat the self-repair test with the sign fixed, on unseen seeds |
| [0049](0049-sae-feature-interpretation.md) | Rung 5: what do the live SAE features encode, and are they more nameable than PCA axes? |
| [0050](0050-capstone-weight-decay-or-interference.md) | Capstone: is it weight decay or the second task that prevents generalization? |
| [0051](0051-content-copy-two-algorithms.md) | Rung 1b: which input of the second layer carries the content-based copy? |
| [0052](0052-circuit-census.md) | Rung 1b: how often does each circuit carry the content-based copy? |
| [0053](0053-capstone-causal-frequencies.md) | Capstone: does the model that generalizes add with a few frequencies? |
| [0054](0054-selfrepair-sources.md) | Rung 7: which later components hide the name movers' direct effect? |
| [0055](0055-sae-features-and-the-copied-token.md) | Rung 5: do the dictionary features follow the token about to be copied? |
| [0056](0056-what-decides-the-circuit.md) | Rung 1b: do the initial weights or the data decide which circuit copies? |
| [0057](0057-weight-decay-and-the-drift.md) | Rung 1b: does weight decay make a copy circuit drift while the behaviour stays? |
| [0058](0058-decay-on-a-settled-circuit.md) | Rung 1b: does weight decay move a copy circuit that has already formed? |
| [0059](0059-weights-marked-dirty-by-their-own-logs.md) | Rung 1b: may two files marked dirty by their own logs be used? |

Numbers 0011-0022 and 0026 were never written (see ADR-0031). All ledgers up to 0030 are
historical and closed, and were moved to the process archive on 2026-11-16; read them as a
dated record of what was planned, not as current status.
Current status lives in [`portfolio/RESULTS.md`](../../portfolio/RESULTS.md).

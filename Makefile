.PHONY: sync test test-cov lint lint-fix typecheck typecheck-strict typecheck-new \
	ci-check reproduce reproduce-quick reproduce-grokking reproduce-induction \
	reproduce-superposition reproduce-patching reproduce-sae \
	reproduce-multiseed verify-claims clean paper paper-check figures \
	reproduce-grokking-probe reproduce-induction-standard reproduce-induction-1layer \
	reproduce-exp3-geometry commitlint-head neuron-ablation \
	reproduce-gpt2 reproduce-gpt2-adr0035 reproduce-pythia reproduce-pythia-ablation reproduce-gpt2-atp explorer gate-status vault-check reproduce-induction-batches reproduce-induction-fixed \
	reproduce-induction-fresh reproduce-notebook \
	reproduce-retune reproduce-retune-control reproduce-retune-offset reproduce-retune-reweight \
	remote-dry-grokking remote-run-grokking remote-run-induction remote-run-capstone remote-run-sweep remote-pin \
	docs-audit reproduce-induction-content reproduce-induction-content-quick \
	reproduce-induction-content-derisk reproduce-induction-content-derisk-fixed \
	reproduce-induction-content-derisk-standard content-verdict \
	remote-dry-induction-content remote-run-induction-content remote-dry-pythia-ablation remote-run-pythia-ablation \
	reproduce-sae-sweep markdown-lint commitlint-new hooks reproduce-induction-content-exp4 check-refs

# --- Shell ---
# The recipes are POSIX verbatim (the CI mirror); Windows GNU Make defaults
# to cmd.exe, which cannot run `code=$$?; if [ ... ]` recipes and misruns the
# `typecheck` target ("unrecognized arguments" passed to mypy). Git ships
# sh.exe at C:\Program Files\Git\bin; resolved at runtime so the documented
# prerequisite ("Git's bin/ on PATH", documented in
# the progress log) is all that is needed. Linux/macOS keep the platform default.
ifneq ($(OS),Windows_NT)
SHELL := /bin/sh
else
SHELL := $(subst \,/,$(firstword $(shell where sh.exe 2>/dev/null)))
endif

# --- Environment ---
# All targets run through `uv run` so they work from any fresh shell after
# `uv sync`, regardless of whether the project venv is activated or not.
# Without it, `make reproduce` / `make verify-claims` silently invoked the
# system interpreter (missing the pinned runtime deps) and `make ci-check`
# invoked system pytest/ruff/mypy. `uv run` is a no-op passthrough inside an
# already-activated venv, so this is safe both ways.
sync:
	uv sync

# --- Testing ---
# `python -m pytest`, not the `pytest` console script: on Windows the
# console-script shim is blocked by Application Control (os error 4551), so
# `make test` failed on the dev machine while the Docker-based Woodpecker
# gate (which runs the same targets) stayed green. The module invocation
# works everywhere and changes nothing about what runs.
test:
	uv run python -m pytest -v --tb=short

test-cov:
	uv run python -m pytest -v --tb=short --cov=src --cov-report=term-missing
# --- Linting ---
# scripts/ joined src/ and tests/ on 2026-10-11. It had been silently out of
# scope, which is how a real NameError (fourier_ablation, undefined at
# scripts/neuron_ablation.py:197) and 107 other findings shipped in a directory
# with zero test coverage.
lint:
	uv run ruff check src/ tests/ scripts/

lint-fix:
	uv run ruff check --fix src/ tests/ scripts/

# Non-blocking: strict mode currently reports 250 errors (2026-11-07 count;
# the 2026-08-01 baseline was 154, +22 by 2026-08-18, +20 since through new
# research code — not from a tool
# upgrade: verified identical under mypy 1.20.2, 2.1.0, and 2.3.0. After fixing a
# python_version mismatch that previously made mypy crash on numpy's stubs
# before checking a single line of src/ — see pyproject.toml
# [tool.mypy]). Mostly missing-generic-args pedantry (dict -> dict[str,
# Any], DataLoader -> DataLoader[Any]), not caught bugs, but 250 is real
# work, not something to silently claim fixed. Tracked as follow-up. Unlike
# `|| true`, this still fails on a genuine mypy crash (exit 2) — see
# .woodpecker/ci.yml for why that distinction matters.
# `python -m mypy`, not the `mypy` console script: on Windows the
# console-script shims are blocked by Application Control (os error 4551),
# so the local mirror of this gate could not run the very commands the
# Woodpecker pipeline runs. The module invocation works everywhere.
typecheck:
	@uv run python -m mypy src/ --ignore-missing-imports; code=$$?; \
	if [ $$code -eq 2 ]; then echo "mypy crashed (exit 2) — failing."; exit 1; fi; \
	exit 0

typecheck-strict:
	uv run python -m mypy src/ --ignore-missing-imports

# Blocking: a small, deliberately-growing allowlist of modules held to
# `mypy --strict` with zero tolerance from the day they were written. New
# modules land here; existing modules move here as their error count is
# paid down — a ratchet, not a someday-fix-it-all pass. src/reproducibility.py,
# src/experiments/checkpointing.py, merge_manifests.py and src/data/datasets.py joined
# on 2026-12-06 once mypy reported no issues on them; exp1-6 and the models are still
# in the non-blocking strict run below.
# The induction modules joined the list on 2026-10-20, when the content task
# made the detector task-aware: a detector whose offsets are wrong is worse
# than no detector, so its types are held to the strict bar from the start.
# The circuit-level measurement (copy_circuit.py) and the verdict module
# (content_verdict.py) joined it on 2026-10-22: the verdict decides what the
# repository claims, so its criteria are typed like the code that measures
# them.
# --follow-imports=silent: without it, mypy also fails this target on
# errors in whatever these two files transitively import (caught in CI —
# see .woodpecker/ci.yml's blocking step comment).
typecheck-new:
	uv run python -m mypy src/results.py src/experiments/runner.py src/experiments/induction_tasks.py src/experiments/induction_detection.py src/experiments/copy_circuit.py src/experiments/content_verdict.py src/models/gpt2.py src/models/attention_only_transformer.py src/models/one_layer_transformer.py src/training/optim.py src/training/loop.py src/evaluation/metrics.py src/evaluation/leakage.py src/experiments/exp7_gpt2_small.py src/reproducibility.py src/experiments/checkpointing.py src/experiments/merge_manifests.py src/data/datasets.py --ignore-missing-imports --follow-imports=silent

# --- CI mirror (local replica of .woodpecker/ci.yml) ---
# Same steps as the pipeline, in the same order: the `gate` step (lint ... docs-audit and
# `src.results verify`), `paper-check`, `markdown-lint`, `commitlint` on HEAD. commitlint
# is pinned at @19 and installed beside a copy of the config, exactly as the pipeline does:
# the config extends @commitlint/config-conventional, which `npx commitlint` alone
# cannot resolve. `commitlint-new` lints everything the push will add (origin/dev..HEAD):
# HEAD alone misses a bad commit that sits below a merge commit.
ci-check: lint vault-check typecheck-new typecheck test-cov check-refs docs-audit verify-claims paper-check markdown-lint commitlint-new commitlint-head

markdown-lint:
	@echo "=== markdownlint (same invocation as the pipeline) ==="
	npx --yes markdownlint-cli2@0.18 "**/*.md" "#.github" "#LICENSE" "#.venv" "#node_modules"

# Run commitlint@19 on a range: $(call commitlint,FROM)  (TO is always HEAD).
define commitlint
	@T=$$(mktemp -d) && npm install --no-save --silent --prefix "$$T" @commitlint/cli@19 @commitlint/config-conventional@19 \
		&& cp commitlint.config.mjs "$$T"/ \
		&& "$$T"/node_modules/.bin/commitlint --from "$(1)" --to HEAD --config "$$T"/commitlint.config.mjs
endef

# Run the gate on HEAD and post the GitHub status `ci/local` (see scripts/gate_status.sh).
gate-status:
	bash scripts/gate_status.sh

commitlint-new:
	@echo "=== commitlint (unpushed commits origin/dev..HEAD) ==="
	$(call commitlint,$(shell git rev-parse --verify --quiet origin/dev >/dev/null && echo origin/dev || echo HEAD~1))
	@echo "commitlint: unpushed commit messages conform."

commitlint-head:
	@echo "=== commitlint (HEAD commit vs parent) ==="
	$(call commitlint,HEAD~1)
	@echo "commitlint: HEAD commit message conforms."

# Install the commit-msg hook that runs commitlint on every message (scripts/hooks/commit-msg).
hooks:
	git config core.hooksPath scripts/hooks
	@echo "hooks: core.hooksPath = scripts/hooks"

# --- Reproducibility ---
# Full-scale run of every surviving rung (Rung 6 was descoped — see
# 07_capstone/research-plan.md). This is hours, not minutes; use
# reproduce-quick for a fast smoke pass.
reproduce: reproduce-induction reproduce-grokking reproduce-superposition reproduce-patching reproduce-sae
	@echo "Done. See figures/ and portfolio/RESULTS.md"

# Rung 2 neuron-ablation characterization (dense-solution evidence). This lives
# in src/experiments/neuron_ablation.py, which is unit-tested and reuses exp2's
# data/model builders.
#
# A second, standalone scripts/neuron_ablation.py used to duplicate this. It was
# deleted on 2026-10-11: it called make_modular_addition_data(P=...) (wrong
# kwarg), treated model(x) as logits when forward() returns a tuple, ablated
# W_out rows instead of neurons, called an undefined fourier_ablation, and looked
# for checkpoints that this repo never writes. Nothing referenced it except twelve
# historical micro-phase roadmaps promising figures/exp2_neuron_ablation.png —
# which this target is what actually produces.
neuron-ablation:
	@echo "=== Rung 2: neuron vs Fourier ablation on dense grokking checkpoints ==="
	uv run python -m src.experiments.neuron_ablation --checkpoints-dir figures --output-dir figures

reproduce-quick:
	@echo "=== Smoke-testing all rungs in --quick mode ==="
	uv run python -m src.experiments.exp1_induction_heads --quick
	uv run python -m src.experiments.exp2_grokking --quick
	uv run python -m src.experiments.exp3_superposition --quick
	uv run python -m src.experiments.exp4_circuit_patching --quick
	uv run python -m src.experiments.exp5_sae_dashboard --quick
	uv run python -m src.experiments.exp6_capstone --quick
	@echo "Done."

# The teaching artifact runs itself end to end from a fresh clone: it trains
# its own tiny joint model on CPU, so it depends on no checkpoint. Executed by
# tests/test_teaching_artifact.py on every CI run — a notebook that CI never
# executes is a notebook that rots, which is what happened to v22.
reproduce-notebook:
	@echo "=== Executing the capstone teaching artifact ==="
	uv run python -m pytest tests/test_teaching_artifact.py -v

# Rung 7 (ADR-0034): the five pre-registered stages on pretrained GPT-2 small.
# Needs the optional `real` extra and a one-time weight download; CPU, about 15 minutes.
reproduce-gpt2:
	@echo "=== Rung 7: the instruments on GPT-2 small ==="
	uv run --extra real python -m src.experiments.exp7_gpt2_small

# Rung 7 (ADR-0035): stages 6 to 8, mean ablation and one-hop path patching. About 55 minutes
# on CPU, resumable seed by seed from checkpoints/adr0035 (delete it to start over).
reproduce-gpt2-adr0035:
	@echo "=== Rung 7: ADR-0035 stages 6 to 8 on GPT-2 small ==="
	uv run --extra real python -m src.experiments.exp7_gpt2_small --adr0035

# Rung 1c (ADR-0037): induction-head formation across 20 Pythia-70m checkpoints (about 6 GB
# of downloads on the first run, resumable from checkpoints/pythia_formation.json).
reproduce-pythia:
	uv run --extra real python -m src.experiments.exp8_pythia_formation

reproduce-pythia-ablation:
	uv run --extra real python -m src.experiments.exp9_pythia_ablation

# Rung 6: attribution patching against activation patching on GPT-2 small (ADR-0040).
reproduce-gpt2-atp:
	uv run --extra real python -m src.experiments.exp10_gpt2_atp
	uv run --extra real python -m src.experiments.exp10_gpt2_atp --heads

# The attention patterns behind the site's head explorer (portfolio/explorer/gpt2_heads.json).
explorer:
	uv run --extra real python -m src.experiments.exp7_gpt2_small --export-explorer

reproduce-grokking:
	@echo "=== Rung 2: Grokking modular addition (FLAGSHIP) ==="
	uv run python -m src.experiments.exp2_grokking

# Micro-Phase 10 (the Evidence Run) pinned canonical configs. The names
# below are the single source of truth for what "standard scale" means —
# Rungs 1/4/5 must use the exp1 --standard config so the cascade measures
# one shared model. The grokking probe is the CPU de-risk step that runs
# BEFORE any GPU hours are spent on P=113.
reproduce-grokking-probe:
	@echo "=== Rung 2: P=59 CPU de-risk probe (canonical hyperparams) ==="
	uv run python -m src.experiments.exp2_grokking --probe

reproduce-induction-standard:
	@echo "=== Rung 1: standard-scale fresh-batches (the domino) ==="
	uv run python -m src.experiments.exp1_induction_heads --standard

reproduce-induction-1layer:
	@echo "=== Rung 1: 1-layer headless lower bound (matched config) ==="
	uv run python -m src.experiments.exp1_induction_heads --standard --n-layers 1

# Rung 1 matched fixed-vs-fresh comparison — the ONE SOLID Rung 1 finding
# (portfolio/RESULTS.md:252-254), previously prose-only with no manifest behind
# it. Two runs, SAME three seeds, differing only in the batch regime, so the
# comparison is apples-to-apples and both arms land in manifests. `--seeds`
# requires identical metric keys across seeds, which is also what lets
# tests/test_manifest_routing.py pin that an explicit --manifest-path wins over
# the default.
reproduce-induction-batches: reproduce-induction-fixed reproduce-induction-fresh
	@echo "Done. See results/exp1_induction_fixed_batches.json and results/exp1_induction_fresh_batches.json"

reproduce-induction-fixed:
	@echo "=== Rung 1 arm A: FIXED batches (the ill-posed regime) ==="
	uv run python -m src.experiments.exp1_induction_heads --batches fixed --vocab-size 256 --seq-len 16 --d-model 24 --n-layers 2 --n-heads 4 --epochs 800 --lr 0.001 --weight-decay 0.1 --batch-size 32 --num-train 256 --seeds 0,1,2 --manifest-path results/exp1_induction_fixed_batches.json

reproduce-induction-fresh:
	@echo "=== Rung 1 arm B: FRESH batches (one new random set per epoch) ==="
	uv run python -m src.experiments.exp1_induction_heads --batches fresh --vocab-size 256 --seq-len 16 --d-model 24 --n-layers 2 --n-heads 4 --epochs 800 --lr 0.001 --weight-decay 0.1 --batch-size 32 --num-train 256 --seeds 0,1,2 --manifest-path results/exp1_induction_fresh_batches.json

reproduce-exp3-geometry:
	@echo "=== Rung 3: pentagon geometry check (5 features -> 2 dims) ==="
	uv run python -m src.experiments.exp3_superposition --geometry-check --sweep-seeds 0,1,2

# --- Rung 1 on the content-based task (issue #200, ADR-0033) ---
# The periodic task cannot separate copying by content from copying by a
# fixed offset, so Rung 1's headline claim is measured on the
# variable-distance task instead. The full protocol (task, thresholds,
# budget, decision rule) is pre-registered in
# 07_capstone/notes/variable-distance-induction-preregistration.md, and the
# 2026-10-22 addendum amends it (vocabulary 256, the mechanism report).
#
# The quick target is the CPU smoke pass: it proves the pipeline, the
# detector and the metrics end to end before a GPU hour is spent, and it
# writes a scratch manifest (results/probe_* is gitignored by design). The
# derisk target is the *pre-registration's* CPU gate: the same geometry at
# the full de-risk budget, with a **tracked** manifest, because a gate whose
# evidence is a gitignored log is not a gate. The full target is the GPU
# run and is deliberately *not* the one the CPU can do: 3000 epochs x 3
# seeds is ~5h on a T4.
reproduce-induction-content-quick:
	@echo "=== Rung 1 (content task): CPU smoke — pipeline, detector, metrics ==="
	uv run python -m src.experiments.exp1_induction_heads --task variable --vocab-size 256 --seq-len 24 --d-model 64 --n-layers 2 --n-heads 4 --epochs 600 --lr 0.001 --weight-decay 0.1 --batch-size 64 --num-train 1024 --batches fresh --seeds 0 --detect-every 100 --save-manifest --manifest-path results/probe_induction_content_quick.json

reproduce-induction-content-derisk:
	@echo "=== Rung 1 (content task): CPU gate, fixed instrument, tracked manifest ==="
	uv run python -m src.experiments.exp1_induction_heads --task variable --vocab-size 256 --seq-len 24 --d-model 64 --n-layers 2 --n-heads 4 --epochs 1500 --lr 0.001 --weight-decay 0.1 --batch-size 64 --num-train 1024 --batches fresh --seeds 0 --detect-every 250 --save-manifest --manifest-path results/induction_content_derisk_fixed.json

# The standard-geometry CPU de-risk: the exact command of the run that was
# killed at epoch 30 (see derisk_standard_manifest.log). Same geometry as
# the GPU run (vocab 256, seq 64, d_model 64, 2L/4H, key 36, four blocks of
# five), 600 epochs, num_train 2048 to keep it feasible on CPU. Run this
# with the machine awake; ~45-90 min.
reproduce-induction-content-derisk-standard:
	@echo "=== Rung 1 (content task): standard-geometry CPU de-risk (600 epochs) ==="
	uv run python -m src.experiments.exp1_induction_heads --task variable --vocab-size 256 --seq-len 64 --d-model 64 --n-layers 2 --n-heads 4 --epochs 600 --lr 0.001 --weight-decay 0.1 --batch-size 64 --num-train 2048 --batches fresh --seeds 0 --detect-every 100 --save-manifest --manifest-path results/induction_content_derisk_standard.json

reproduce-induction-content:
	@echo "=== Rung 1 (content task): the pre-registered run (GPU, 3 seeds x 3000 epochs) ==="
	uv run python -m src.experiments.exp1_induction_heads --content-standard --seeds 0,1,2 --checkpoint-dir checkpoints/induction_content --checkpoint-every 250 --resume --detect-every 50 --manifest-path results/induction_content.json

# Rung 4 content addendum (issue #200, criterion 7): causal ablation measured on
# the existing 3000-epoch checkpoints (seed 0/1/2, git_sha=88147ee, task=variable,
# arch AttentionOnlyTransformer 2L/64d/4H). This is NOT a re-run of training — the
# checkpoints already exist; exp4 only loads them and runs activation/path patching.
# Runs locally on CPU, dated as an addendum. The verdict stays PARTIAL because
# exp4 was measured after the fact; see portfolio/RESULTS.md.
reproduce-induction-content-exp4:
	@echo "=== Rung 4 (content task): exp4 causal ablation on existing checkpoints (addendum, CPU) ==="
	uv run python -m src.experiments.exp4_circuit_patching \
		--from-checkpoint results/remote/induction-content/output/repo/checkpoints/induction_content \
		--seeds 0,1,2 \
		--source-task variable \
		--source-vocab-size 256 --source-seq-len 64 --source-d-model 64 --source-n-layers 2 --source-n-heads 4 \
		--manifest-path results/exp4_content.json \
		--counterfactual minimal-pair
	@echo "exp4 addendum manifest written to results/exp4_content.json"

# The verdict of issue #200, computed by the tested module (not by a
# notebook cell): the seven frozen criteria, joined across the exp1 and
# exp4 manifests. The exp4 manifest is optional — without it the causal
# criterion is *not measured* and the run says so. The JSON artifact is
# saved next to the manifests; it is not a ResultsManifest and is therefore
# never pinned as one.
# The verdict is conditional: exp4 is optional (a valid negative may skip it).
# If results/exp4_content.json is missing, criterion 7 is NOT MEASURED and the
# verdict can still be computed. content_verdict.json is a DERIVED artifact
# (not a ResultsManifest): it is NOT tracked (it is gitignored), it is
# regenerated by `make content-verdict`, and portfolio/RESULTS.md cites it with
# the tags of its input manifests (induction_content.json, and
# exp4_content.json when it exists).
content-verdict:
	@echo "=== The content task's verdict (the seven pre-registered criteria) ==="
	uv run python -m src.experiments.content_verdict --exp1 results/induction_content.json --exp4 results/exp4_content.json --output results/content_verdict.json

# --- Retune A/B (Micro-Phase 89, Row 2) ---
# Frozen 500-step arms, seed 0, warmup 100, probe manifests only.
# Control: the frozen shakedown config at short horizon.
# Offset (Arm A): modular ids in [2048, 2161), pad 2161 — disjoint from
#   induction [0, 2048); tests the shared-embedding interference hypothesis.
# Reweight (Arm B): modular 5.0 / induction 0.5 (10x relative boost) —
#   modular supervises 1 token vs induction's 127, so 1.0/1.0 lets
#   induction dominate; tests the schedule hypothesis.
# Single score: modular accuracy off chance (1/113). No 20k launch before it.
reproduce-retune: reproduce-retune-control reproduce-retune-offset reproduce-retune-reweight
	@echo "Done. See results/probe_capstone_ab_*.json"

reproduce-retune-control:
	@echo "=== Capstone retune A/B: control (500 steps, probe manifest) ==="
	uv run python -m src.experiments.exp6_capstone --seed 0 --steps 500 --warmup-steps 100 --checkpoint-every 500 --save-model --manifest-path results/probe_capstone_ab_control.json

reproduce-retune-offset:
	@echo "=== Capstone retune A/B: vocab-offset arm (500 steps) ==="
	uv run python -m src.experiments.exp6_capstone --seed 0 --steps 500 --warmup-steps 100 --checkpoint-every 500 --save-model --vocab-offset 2048 --manifest-path results/probe_capstone_ab_offset.json

reproduce-retune-reweight:
	@echo "=== Capstone retune A/B: reweight arm (500 steps) ==="
	uv run python -m src.experiments.exp6_capstone --seed 0 --steps 500 --warmup-steps 100 --checkpoint-every 500 --save-model --modular-weight 5.0 --induction-weight 0.5 --manifest-path results/probe_capstone_ab_reweight.json

reproduce-induction:
	@echo "=== Rung 1: Induction heads ==="
	uv run python -m src.experiments.exp1_induction_heads

reproduce-superposition:
	@echo "=== Rung 3: Superposition geometry ==="
	uv run python -m src.experiments.exp3_superposition

reproduce-patching:
	@echo "=== Rung 4: Circuit verification via activation/path patching ==="
	uv run python -m src.experiments.exp4_circuit_patching

# ADR-0036: the Rung 5 dictionary-size sweep. One manifest per size from the SAME checkpoint,
# arguments and seed as the 512 reference (results/exp5_real_activations.json); only
# --n-features changes. Hours on CPU: run it one size at a time (`make reproduce-sae-sweep SAE_N=64`)
# from a clean clone, so the manifests record git_dirty: false.
# ADR-0041 repeats it on the checkpoints of model seeds 1 and 2 (`SAE_MODEL_SEED=1`); model seed 0
# keeps the ADR-0036 file names, the others get an `_m<seed>` suffix.
SAE_MODEL_SEED ?= 0
SAE_CKPT ?= results/remote/induction-standard-v2/output/repo/checkpoints/induction_standard/exp1_checkpoint_seed$(SAE_MODEL_SEED).pt
SAE_N ?= 64 128 256
# ADR-0038 repeats the sweep with SAE seeds 43 and 44 (`SAE_SEEDS="43 44"`); seed 42 keeps
# the ADR-0036 file names.
SAE_SEEDS ?= 42
# ADR-0043 resamples dead features every SAE_RESAMPLE epochs (0 is off; adds an `_r<N>` suffix).
SAE_RESAMPLE ?= 0
reproduce-sae-sweep:
	@for n in $(SAE_N); do for seed in $(SAE_SEEDS); do suffix=; [ $$seed = 42 ] || suffix=_s$$seed; [ $(SAE_MODEL_SEED) = 0 ] || suffix=$$suffix"_m$(SAE_MODEL_SEED)"; [ $(SAE_RESAMPLE) = 0 ] || suffix=$$suffix"_r$(SAE_RESAMPLE)"; 		echo "=== Rung 5 sweep: dictionary of $$n features ==="; 		uv run python -m src.experiments.exp5_sae_dashboard --n-features $$n --seeds $$seed --resample-dead-every $(SAE_RESAMPLE) 			--activations-from "$(SAE_CKPT)" --source-vocab-size 2048 --source-seq-len 64 			--source-d-model 64 --source-n-layers 2 --source-n-heads 4 --source-task periodic 			--source-model-seed $(SAE_MODEL_SEED) --source-git-sha 191cde3 --source-epochs 3000 			--manifest-path results/exp5_sae_n$$n$$suffix.json || exit 1; 	done; done

reproduce-sae:
	@echo "=== Rung 5: SAE feature dashboard ==="
	uv run python -m src.experiments.exp5_sae_dashboard

# --- Multi-seed provenance (Micro-Phase 8, the Evidence Pass) ---
# `--seeds` support lands per-experiment as each rung is re-verified. exp2
# (grokking) has it but its standard-scale manifest comes from the Colab run
# via scripts/pin_colab_run.py — running P=113 x3 seeds here would burn CPU
# hours. exp5 (SAE) gained --seeds in Micro-Phase 10 but is left out of this
# target to keep the clean-clone gate fast; its manifest is produced by the
# explicit `--seeds` invocation when the real-activation re-test runs.
# IMPORTANT (fixed 2026-08-05): these must reproduce the exact configs behind
# the committed manifests / portfolio/RESULTS.md, NOT blanket `--quick`.
# exp1's Tiny multi-seed table is the 150-epoch fresh-batches config and exp3's
# is single_sparsity=0.01 at 600 epochs/8000 samples; `--quick` silently
# swapped both for the reduced config (500/2000 epochs, no single_sparsity),
# producing numbers that did not match the claims. exp4's quick config is the
# one its committed manifest actually used, so it stays `--quick`.
reproduce-multiseed:
	@echo "=== Multi-seed runs -> results/*.json ==="
	uv run python -m src.experiments.exp1_induction_heads --fresh-batches --vocab-size 256 --seq-len 16 --d-model 24 --n-layers 2 --n-heads 4 --epochs 150 --lr 0.001 --weight-decay 0.1 --batch-size 32 --num-train 256 --seeds 0,1,2
	uv run python -m src.experiments.exp3_superposition --epochs 600 --num-samples 8000 --batch-size 512 --single-sparsity 0.01 --seeds 0,1,2
	uv run python -m src.experiments.exp4_circuit_patching --quick --seeds 0,1,2
	@echo "Done. See results/*.json"

# Fails if a headline number in portfolio/RESULTS.md has no manifest
# backing it (no <!-- manifest: results/<exp>.json --> tag, or a tag
# pointing at a manifest that doesn't exist / doesn't match its own seed
# count). See src/results.py.
verify-claims:
	uv run python -m src.results verify

# Bibliography hygiene: no placeholder arXiv/DOI ids, every cited key exists.
check-refs:
	uv run python scripts/check_refs.py

# --- Record audit ---
# `verify-claims` checks that the manifests exist and that every tag
# resolves. It does not check the *prose* around the tags, and that is where
# this repository's record drifted on 2026-10-20: the paper's limitations,
# the writeup, the skill tree and the README still stated claims their own
# manifests had already falsified, and the green CI could not see it.
#
# This target is the ratchet: a list of known-false statements that must
# stay false, plus the requirement that every current-facing document names
# the manifest behind the status it states. See scripts/docs_audit.py.
docs-audit:
	uv run python scripts/docs_audit.py

# --- Vault gate (CLAUDE.md: "Every note links at least 2 other notes") ---
# The rule was written down in CLAUDE.md but enforced by nothing, so 20 of 124
# notes were silently in violation. `check_vault.py` checks link degree, tag
# schema, and frontmatter presence across 01..07. See scripts/check_vault.py.
vault-check:
	uv run python scripts/check_vault.py
	uv run python scripts/check_links.py

# --- Curated figure set ---
# portfolio/figures/ is TRACKED and used by the paper and RESULTS.md; the
# scratch figures/ is gitignored. They had drifted (different bytes, different
# dates), so a clone saw a stale set while the author's disk had newer ones.
# This target makes the tracked set a build product instead of a hand-copied
# snapshot: run the cheap reproducible experiments, then copy only the figures
# that the tracked documents actually cite. figures/ stays scratch.
figures:
	@echo "=== Rebuilding portfolio/figures/ from the manifests ==="
	@echo "note: the exp1 arm writes a scratch manifest (probe_*_quick.json is gitignored),"
	@echo "so regenerating the figures cannot overwrite the tracked flagship manifest with"
	@echo "a dirty-tree record."
	uv run python -m src.experiments.exp1_induction_heads --fresh-batches --vocab-size 256 --seq-len 16 --d-model 24 --n-layers 2 --n-heads 4 --epochs 150 --lr 0.001 --weight-decay 0.1 --batch-size 32 --num-train 256 --seeds 0,1,2 --manifest-path results/probe_exp1_figures_quick.json
	uv run python -m src.experiments.exp3_superposition --epochs 600 --num-samples 8000 --batch-size 512 --single-sparsity 0.01 --seeds 0,1,2
	uv run python -m src.experiments.exp4_circuit_patching --quick --seeds 0,1,2
	uv run python -m src.experiments.exp5_sae_dashboard --quick
	# The three figures drawn only from tracked manifests are written straight into the curated set.
	uv run python scripts/plot_sae_sweep.py
	uv run python scripts/plot_pythia_formation.py
	uv run python scripts/plot_gpt2_atp.py
	@echo "Experiment figures regenerated in figures/; the three manifest plots in portfolio/figures/."

# --- Paper (Micro-Phase 16: the drift fix) ---
# Compiles portfolio/paper/main.tex. Graceful when no LaTeX toolchain is
# installed (common on CI/dev machines): the source is the artifact, the PDF
# is a build product, so a missing toolchain is a message, not a failure.
paper:
	@echo "=== Compiling portfolio/paper/main.tex ==="
	@if command -v latexmk >/dev/null 2>&1; then \
		cd portfolio/paper && latexmk -pdf main.tex; \
	elif command -v pdflatex >/dev/null 2>&1; then \
		cd portfolio/paper && pdflatex -interaction=nonstopmode main.tex && pdflatex -interaction=nonstopmode main.tex; \
	else \
		echo "No LaTeX toolchain found (latexmk/pdflatex). The paper source is portfolio/paper/main.tex; install TeX Live/MiKTeX or compile on Overleaf."; \
	fi

# paper-check is the non-graceful companion of `paper`: it fails when no
# LaTeX toolchain is available or when the document does not compile.
# Intended for the Woodpecker gate (Docker image ships LuaLaTeX), not for
# dev machines without TeX. `make paper` stays graceful.
paper-check:
	@echo "=== paper-check: compiling portfolio/paper/main.tex (fails hard) ==="
	@if command -v latexmk >/dev/null 2>&1; then \
		cd portfolio/paper && latexmk -pdf -lualatex -interaction=nonstopmode -halt-on-error main.tex; \
	else \
		echo "No LaTeX toolchain found — paper-check requires latexmk + LuaLaTeX." >&2; \
		exit 1; \
	fi
	@test -f portfolio/paper/main.pdf || { echo "main.pdf not produced — paper-check failed." >&2; exit 1; }
	@grep -q '\\cite' portfolio/paper/main.tex || { echo "main.tex has no cite commands: the bibliography is empty." >&2; exit 1; }
	@echo "paper-check: main.pdf compiled."


# --- Remote GPU runs (Kaggle/Colab; see docs/agents/gpu-runs.md) ---
# The GPU work this repo ran (issue #200, the content-based induction task) and the
# work it descoped (issue #168, the phase-diagram protocol ablation) runs on free
# Kaggle/Colab GPUs through one contract: the notebook clones a pinned ref,
# the experiment writes its own manifest via --seeds --manifest-path, the
# driver downloads it, and pin_remote_run.py validates + installs it.
# Nothing here commits: the human commits after verify-claims is green.
#
# GPU_BRANCH: the pushed ref the remote run pins. Never "main": a moving tree
#             invalidates exp1's resume (git_sha is compared with HEAD) and the
#             pinner's _git_sha_exists. Use an immutable tag (e.g. v1.1.0-rc2).
# GPU_USER:   your Kaggle username (default: alessiobrillo; override with
#             GPU_USER=<you> make remote-run-...).
# PIN_FROM:   directory of downloaded manifests for `make remote-pin`.
GPU_BRANCH ?= v1.1.0-rc2
GPU_USER ?= alessiobrillo
PIN_FROM ?= results/remote

ifeq ($(GPU_BRANCH),main)
$(error GPU_BRANCH cannot be main: pin an immutable tag, e.g. v1.1.0-rc2)
endif

remote-dry-grokking:
	@echo "=== Validate the grokking GPU notebook without pushing ==="
	uv run python scripts/kaggle_run.py --notebook notebooks/kaggle_grokking_p113.ipynb --branch $(GPU_BRANCH) --dry-run

remote-run-grokking:
	@echo "=== Rung 2: P=113 positive control + energy-metric re-judgement (GPU) ==="
	uv run --extra remote python scripts/kaggle_run.py --notebook notebooks/kaggle_grokking_p113.ipynb --branch $(GPU_BRANCH) --user $(GPU_USER) --poll --download

remote-run-induction:
	@echo "=== Rung 1/4/5: scaled induction run + head-validation cascade (GPU) ==="
	uv run --extra remote python scripts/kaggle_run.py --notebook notebooks/kaggle_induction_standard.ipynb --branch $(GPU_BRANCH) --user $(GPU_USER) --poll --download

remote-dry-induction-content:
	@echo "=== Validate the content-based induction GPU notebook without pushing ==="
	uv run python scripts/kaggle_run.py --notebook notebooks/kaggle_induction_content.ipynb --branch $(GPU_BRANCH) --dry-run

remote-run-induction-content:
	@echo "=== Rung 1: content-based induction task, 3 seeds x 3000 epochs (GPU, issue #200) ==="
	uv run --extra remote python scripts/kaggle_run.py --notebook notebooks/kaggle_induction_content.ipynb --branch $(GPU_BRANCH) --user $(GPU_USER) --poll --download

remote-dry-pythia-ablation:
	@echo "=== Validate the Pythia ablation GPU notebook without pushing ==="
	uv run python scripts/kaggle_run.py --notebook notebooks/kaggle_pythia_ablation.ipynb --branch $(GPU_BRANCH) --dry-run

remote-run-pythia-ablation:
	@echo "=== Rung 1c: ablate the Pythia-70m induction head, ADR-0039 (GPU) ==="
	uv run --extra remote python scripts/kaggle_run.py --notebook notebooks/kaggle_pythia_ablation.ipynb --branch $(GPU_BRANCH) --user $(GPU_USER) --poll --download

remote-run-capstone:
	@echo "=== Capstone: 3 seeds x 20k steps (GPU) ==="
	uv run --extra remote python scripts/kaggle_run.py --notebook notebooks/kaggle_capstone_20k.ipynb --branch $(GPU_BRANCH) --user $(GPU_USER) --poll --download

remote-run-sweep:
	@echo "=== Phase-diagram sweep: protocol ablation from the Nanda-faithful baseline (GPU) ==="
	uv run --extra remote python scripts/kaggle_run.py --notebook notebooks/kaggle_phase_sweep.ipynb --branch $(GPU_BRANCH) --user $(GPU_USER) --poll --download

remote-pin:
	@echo "=== Validating and installing remote-run manifests (fail-closed) ==="
	uv run python scripts/pin_remote_run.py --from $(PIN_FROM)

# --- Cleanup ---
clean:
	@echo "=== Cleaning temporary artifacts ==="
	-uv run python -c "import shutil, pathlib; [shutil.rmtree(p) for p in pathlib.Path('.').rglob('__pycache__')]"
	-uv run python -c "import pathlib; [p.unlink() for p in pathlib.Path('.').rglob('*.pyc')]"
	-rm -rf .pytest_cache .ruff_cache .mypy_cache

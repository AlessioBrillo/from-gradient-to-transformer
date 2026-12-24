.PHONY: sync test test-cov lint lint-fix typecheck \
	ci-check reproduce reproduce-quick reproduce-grokking reproduce-induction \
	reproduce-superposition reproduce-patching reproduce-sae \
	reproduce-multiseed verify-claims clean paper paper-check figures \
	reproduce-grokking-probe reproduce-induction-standard \
	reproduce-exp3-geometry commitlint-head \
	reproduce-gpt2 reproduce-gpt2-adr0035 reproduce-pythia reproduce-pythia-ablation reproduce-gpt2-atp reproduce-gpt2-l9h6 explorer gate-status vault-check reproduce-induction-batches reproduce-induction-fixed \
	reproduce-induction-fresh reproduce-notebook \
	reproduce-retune reproduce-retune-control reproduce-retune-offset reproduce-retune-reweight \
	remote-dry-grokking remote-run-grokking remote-run-induction remote-run-capstone remote-pin \
	docs-audit reproduce-induction-content \
	reproduce-induction-content-derisk reproduce-induction-content-derisk-fixed \
	reproduce-induction-content-derisk-standard content-verdict \
	remote-dry-induction-content remote-run-induction-content remote-dry-pythia-ablation remote-run-pythia-ablation \
	reproduce-sae-sweep reproduce-copy-channels reproduce-key-frequencies reproduce-grokking-progress \
	reproduce-sae-fidelity reproduce-sae-features reproduce-selfrepair reproduce-capstone-memorization \
	remote-run-capstone-decay markdown-lint commitlint-new hooks reproduce-induction-content-exp4 check-refs measure-circuit-census \
	reproduce-sae-copied-token reproduce-repair-sources

# --- Shell ---
# Recipes are POSIX (the CI mirror). On Windows, GNU Make would default to cmd.exe, so use
# the sh.exe that Git ships.
ifneq ($(OS),Windows_NT)
SHELL := /bin/sh
else
SHELL := $(subst \,/,$(firstword $(shell where sh.exe 2>/dev/null)))
endif

# --- Environment ---
# Every target goes through `uv run`, so it works from a fresh shell after `uv sync`.
sync:
	uv sync

# --- Testing ---
# `python -m pytest`/`python -m mypy`, not the console scripts: Application Control blocks
# the Windows shims (os error 4551).
test:
	uv run python -m pytest -v --tb=short

test-cov:
	uv run python -m pytest -v --tb=short --cov=src --cov-report=term-missing
# --- Linting ---
# scripts/ is linted like src/ and tests/.
lint:
	uv run ruff check src/ tests/ scripts/

lint-fix:
	uv run ruff check --fix src/ tests/ scripts/

# Blocking: all of src/ passes `mypy --strict`.
typecheck:
	uv run python -m mypy src/

# --- CI mirror (local replica of .woodpecker/ci.yml, same steps and order) ---
# `commitlint-new` lints everything the push will add (origin/dev..HEAD); HEAD alone would
# miss a bad commit below a merge commit.
ci-check: lint vault-check typecheck test-cov check-refs docs-audit verify-claims paper-check markdown-lint commitlint-new commitlint-head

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
# `reproduce` runs the CPU-feasible rungs at the configs behind the cited manifests. Rung 1
# (standard), Rung 2 (P=113) and the Rung 4/5 standard runs that read Rung 1's checkpoint
# are GPU runs: see docs/agents/gpu-runs.md. `reproduce-quick` is the smoke pass.
reproduce: reproduce-induction-standard reproduce-grokking reproduce-superposition reproduce-patching reproduce-sae
	@echo "Done. See figures/ and portfolio/RESULTS.md"

reproduce-quick:
	@echo "=== Smoke-testing all rungs in --quick mode ==="
	uv run python -m src.experiments.exp1_induction_heads --quick
	uv run python -m src.experiments.exp2_grokking --quick
	uv run python -m src.experiments.exp3_superposition --quick
	uv run python -m src.experiments.exp4_circuit_patching --quick
	uv run python -m src.experiments.exp5_sae_dashboard --quick
	uv run python -m src.experiments.exp6_capstone --quick
	@echo "Done."

# The public notebook runs on a CPU without training; CI executes it.
reproduce-notebook:
	@echo "=== Executing notebooks/break_the_instrument.ipynb ==="
	uv run python -m pytest tests/test_break_the_instrument.py -v

# Rung 7 (ADR-0034): five pre-registered stages on GPT-2 small. Needs the `real` extra and a
# one-time weight download; CPU, about 15 minutes.
reproduce-gpt2:
	@echo "=== Rung 7: the instruments on GPT-2 small ==="
	uv run --extra real python -m src.experiments.exp7_gpt2_small

# Rung 7 (ADR-0035): stages 6 to 8. About 55 minutes on CPU, resumable from checkpoints/adr0035.
reproduce-gpt2-adr0035:
	@echo "=== Rung 7: ADR-0035 stages 6 to 8 on GPT-2 small ==="
	uv run --extra real python -m src.experiments.exp7_gpt2_small --adr0035

# Rung 1c (ADR-0037): 20 Pythia-70m checkpoints (about 6 GB of downloads, resumable).
reproduce-pythia:
	uv run --extra real python -m src.experiments.exp8_pythia_formation

reproduce-pythia-ablation:
	uv run --extra real python -m src.experiments.exp9_pythia_ablation

# Rung 6: attribution patching against activation patching on GPT-2 small (ADR-0040).
reproduce-gpt2-atp:
	uv run --extra real python -m src.experiments.exp10_gpt2_atp
	uv run --extra real python -m src.experiments.exp10_gpt2_atp --heads

# Rung 6: why L9H6 is a name mover by direct path only (ADR-0042).
reproduce-gpt2-l9h6:
	uv run --extra real python -m src.experiments.exp11_gpt2_l9h6

# The attention patterns behind the site's head explorer (portfolio/explorer/gpt2_heads.json).
explorer:
	uv run --extra real python -m src.experiments.exp7_gpt2_small --export-explorer

reproduce-grokking:
	@echo "=== Rung 2: Grokking modular addition (FLAGSHIP) ==="
	uv run python -m src.experiments.exp2_grokking

# Canonical "standard scale" configs. Rungs 1/4/5 share the exp1 --standard model; the P=59
# probe is the CPU de-risk step that runs before any GPU hours are spent on P=113.
reproduce-grokking-probe:
	@echo "=== Rung 2: P=59 CPU de-risk probe (canonical hyperparams) ==="
	uv run python -m src.experiments.exp2_grokking --probe

reproduce-induction-standard:
	@echo "=== Rung 1: standard-scale fresh-batches (the domino) ==="
	uv run python -m src.experiments.exp1_induction_heads --standard

# Rung 1 matched fixed-vs-fresh comparison: same three seeds, differing only in batch regime.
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
# Protocol: docs/adr/0033-variable-distance-preregistration.md. `derisk` is the
# pre-registration's CPU gate with a tracked manifest; the full run is GPU (3 seeds x 3000
# epochs, about 5 h on a T4).
reproduce-induction-content-derisk:
	@echo "=== Rung 1 (content task): CPU gate, fixed instrument, tracked manifest ==="
	uv run python -m src.experiments.exp1_induction_heads --task variable --vocab-size 256 --seq-len 24 --d-model 64 --n-layers 2 --n-heads 4 --epochs 1500 --lr 0.001 --weight-decay 0.1 --batch-size 64 --num-train 1024 --batches fresh --seeds 0 --detect-every 250 --save-manifest --manifest-path results/induction_content_derisk_fixed.json

# Standard-geometry CPU de-risk, 600 epochs, about 45 to 90 minutes.
reproduce-induction-content-derisk-standard:
	@echo "=== Rung 1 (content task): standard-geometry CPU de-risk (600 epochs) ==="
	uv run python -m src.experiments.exp1_induction_heads --task variable --vocab-size 256 --seq-len 64 --d-model 64 --n-layers 2 --n-heads 4 --epochs 600 --lr 0.001 --weight-decay 0.1 --batch-size 64 --num-train 2048 --batches fresh --seeds 0 --detect-every 100 --save-manifest --manifest-path results/induction_content_derisk_standard.json

reproduce-induction-content:
	@echo "=== Rung 1 (content task): the pre-registered run (GPU, 3 seeds x 3000 epochs) ==="
	uv run python -m src.experiments.exp1_induction_heads --content-standard --seeds 0,1,2 --checkpoint-dir checkpoints/induction_content --checkpoint-every 250 --resume --detect-every 50 --manifest-path results/induction_content.json

# Rung 4 content addendum (criterion 7): exp4 on the existing 3000-epoch checkpoints, CPU. Not
# a re-run of training; the verdict stays PARTIAL because it was measured after the fact.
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

# The content task's verdict (seven frozen criteria) joined across the exp1 and exp4 manifests.
# Derived artifact, gitignored; without exp4_content.json criterion 7 is reported NOT MEASURED.
content-verdict:
	@echo "=== The content task's verdict (the seven pre-registered criteria) ==="
	uv run python -m src.experiments.content_verdict --exp1 results/induction_content.json --exp4 results/exp4_content.json --output results/content_verdict.json

# --- Capstone retune probes (500 steps from scratch, seed 0) ---
# Too short to say anything: every task is at chance in every arm (Honesty Ledger, 2026-12-23).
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

# ADR-0036: Rung 5 dictionary-size sweep from the same checkpoint and seed as the 512 reference;
# only --n-features changes. Hours on CPU: one size at a time (`SAE_N=64`), from a clean clone.
# ADR-0038: `SAE_SEEDS="43 44"`. ADR-0041: `SAE_MODEL_SEED=1`. ADR-0043: `SAE_RESAMPLE=<N>`.
# Non-default values add `_s<seed>`, `_m<seed>`, `_r<N>` to the manifest name.
SAE_MODEL_SEED ?= 0
SAE_CKPT ?= results/remote/induction-standard-v2/output/repo/checkpoints/induction_standard/exp1_checkpoint_seed$(SAE_MODEL_SEED).pt
SAE_N ?= 64 128 256
SAE_SEEDS ?= 42
SAE_RESAMPLE ?= 0
reproduce-sae-sweep:
	@for n in $(SAE_N); do for seed in $(SAE_SEEDS); do suffix=; [ $$seed = 42 ] || suffix=_s$$seed; [ $(SAE_MODEL_SEED) = 0 ] || suffix=$$suffix"_m$(SAE_MODEL_SEED)"; [ $(SAE_RESAMPLE) = 0 ] || suffix=$$suffix"_r$(SAE_RESAMPLE)"; 		echo "=== Rung 5 sweep: dictionary of $$n features ==="; 		uv run python -m src.experiments.exp5_sae_dashboard --n-features $$n --seeds $$seed --resample-dead-every $(SAE_RESAMPLE) 			--activations-from "$(SAE_CKPT)" --source-vocab-size 2048 --source-seq-len 64 			--source-d-model 64 --source-n-layers 2 --source-n-heads 4 --source-task periodic 			--source-model-seed $(SAE_MODEL_SEED) --source-git-sha 191cde3 --source-epochs 3000 			--manifest-path results/exp5_sae_n$$n$$suffix.json || exit 1; 	done; done

reproduce-sae:
	@echo "=== Rung 5: SAE feature dashboard ==="
	uv run python -m src.experiments.exp5_sae_dashboard

# --- Follow-up measurements (ADR-0044 to ADR-0051) ---
# The ones that read checkpoints need the downloaded runs under results/remote/.
# The training half needs a GPU: notebooks/kaggle_circuit_census.ipynb.
measure-circuit-census:
	uv run python -m src.experiments.exp14_circuit_census measure

reproduce-copy-channels:
	uv run python -m src.experiments.exp13_copy_channels

reproduce-key-frequencies:
	uv run python -m src.experiments.exp2_frequency

reproduce-grokking-progress:
	uv run python -m src.experiments.exp2_progress

reproduce-sae-fidelity:
	uv run python -m src.experiments.exp5_fidelity

reproduce-sae-features:
	uv run python -m src.experiments.exp5_features

reproduce-sae-copied-token:
	uv run python -m src.experiments.exp5_copied_token

reproduce-repair-sources:
	uv run --extra real python -m src.experiments.exp15_repair_sources

reproduce-selfrepair:
	uv run --extra real python -m src.experiments.exp12_selfrepair --adr0048

reproduce-capstone-memorization:
	uv run python -m src.experiments.exp6_memorization

# --- Multi-seed runs ---
# Must reproduce the exact configs behind the committed manifests, not blanket `--quick`.
reproduce-multiseed:
	@echo "=== Multi-seed runs -> results/*.json ==="
	uv run python -m src.experiments.exp1_induction_heads --fresh-batches --vocab-size 256 --seq-len 16 --d-model 24 --n-layers 2 --n-heads 4 --epochs 150 --lr 0.001 --weight-decay 0.1 --batch-size 32 --num-train 256 --seeds 0,1,2
	uv run python -m src.experiments.exp3_superposition --epochs 600 --num-samples 8000 --batch-size 512 --single-sparsity 0.01 --seeds 0,1,2
	uv run python -m src.experiments.exp4_circuit_patching --quick --seeds 0,1,2
	@echo "Done. See results/*.json"

# Every claim tag resolves to a tracked, seeded manifest (src/results.py).
verify-claims:
	uv run python -m src.results verify

# Bibliography hygiene: no placeholder arXiv/DOI ids, every cited key exists.
check-refs:
	uv run python scripts/check_refs.py

# --- Record audit ---
# `verify-claims` checks the tags; `docs-audit` checks the prose and tables around them against
# the manifests and a ratchet of retracted claims (scripts/docs_audit.py).
docs-audit:
	uv run python scripts/docs_audit.py
	uv run python -m src.status_table --check
	uv run python -m src.paper_numbers

# --- Vault gate: link degree, tag schema and frontmatter across 01..07 ---
vault-check:
	uv run python scripts/check_vault.py --require-authorship
	uv run python scripts/check_links.py

# --- Curated figure set ---
# portfolio/figures/ is tracked and is a build product; scratch figures/ is gitignored. The exp1
# arm writes a scratch manifest so this cannot overwrite the tracked flagship manifest.
figures:
	@echo "=== Rebuilding portfolio/figures/ from the manifests ==="
	uv run python -m src.experiments.exp1_induction_heads --fresh-batches --vocab-size 256 --seq-len 16 --d-model 24 --n-layers 2 --n-heads 4 --epochs 150 --lr 0.001 --weight-decay 0.1 --batch-size 32 --num-train 256 --seeds 0,1,2 --manifest-path results/probe_exp1_figures_quick.json
	uv run python -m src.experiments.exp3_superposition --epochs 600 --num-samples 8000 --batch-size 512 --single-sparsity 0.01 --seeds 0,1,2
	uv run python -m src.experiments.exp4_circuit_patching --quick --seeds 0,1,2
	uv run python -m src.experiments.exp5_sae_dashboard --quick
	# The three figures drawn only from tracked manifests are written straight into the curated set.
	uv run python scripts/plot_sae_sweep.py
	uv run python scripts/plot_circuit_census.py
	uv run python scripts/plot_pythia_formation.py
	uv run python scripts/plot_gpt2_atp.py
	@echo "Experiment figures regenerated in figures/; the three manifest plots in portfolio/figures/."

# --- Paper (portfolio/paper/main.tex); the PDF is a build product ---
paper:
	@echo "=== Compiling portfolio/paper/main.tex ==="
	@if command -v latexmk >/dev/null 2>&1; then \
		cd portfolio/paper && latexmk -pdf main.tex; \
	elif command -v pdflatex >/dev/null 2>&1; then \
		cd portfolio/paper && pdflatex -interaction=nonstopmode main.tex && pdflatex -interaction=nonstopmode main.tex; \
	else \
		echo "No LaTeX toolchain found (latexmk/pdflatex). The paper source is portfolio/paper/main.tex; install TeX Live/MiKTeX or compile on Overleaf."; \
	fi

# `paper-check` fails hard without LaTeX or on a compile error (the gate image ships LuaLaTeX).
paper-check:
	@echo "=== paper-check: compiling portfolio/paper/main.tex (fails hard) ==="
	@if command -v latexmk >/dev/null 2>&1; then \
		cd portfolio/paper && latexmk -pdf -lualatex -interaction=nonstopmode -halt-on-error main.tex workshop.tex; \
	else \
		echo "No LaTeX toolchain found — paper-check requires latexmk + LuaLaTeX." >&2; \
		exit 1; \
	fi
	@test -f portfolio/paper/main.pdf && test -f portfolio/paper/workshop.pdf || { echo "a PDF was not produced — paper-check failed." >&2; exit 1; }
	@grep -q '\\cite' portfolio/paper/main.tex || { echo "main.tex has no cite commands: the bibliography is empty." >&2; exit 1; }
	@echo "paper-check: main.pdf compiled."


# --- Remote GPU runs (Kaggle/Colab; docs/agents/gpu-runs.md) ---
# The notebook clones a pinned ref, the experiment writes its manifest, the driver downloads it
# and pin_remote_run.py validates and installs it. Nothing here commits.
# GPU_BRANCH is required for remote-run-* and remote-dry-*: an immutable tag, never main (a
# moving tree invalidates resume). GPU_USER: Kaggle username. PIN_FROM: downloaded manifests.
GPU_BRANCH ?=
GPU_USER ?= alessiobrillo
PIN_FROM ?= results/remote

ifneq ($(filter remote-run-% remote-dry-%,$(MAKECMDGOALS)),)
ifeq ($(GPU_BRANCH),)
$(error set GPU_BRANCH=<immutable tag>)
endif
ifeq ($(GPU_BRANCH),main)
$(error GPU_BRANCH cannot be main: pin an immutable tag)
endif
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

remote-run-capstone-decay:
	@echo "=== Capstone: weight decay or interference (ADR-0050, GPU) ==="
	uv run --extra remote python scripts/kaggle_run.py --notebook notebooks/kaggle_capstone_decay.ipynb --branch $(GPU_BRANCH) --user $(GPU_USER) --poll --download

remote-pin:
	@echo "=== Validating and installing remote-run manifests (fail-closed) ==="
	uv run python scripts/pin_remote_run.py --from $(PIN_FROM)

# --- Cleanup ---
clean:
	@echo "=== Cleaning temporary artifacts ==="
	-uv run python -c "import shutil, pathlib; [shutil.rmtree(p) for p in pathlib.Path('.').rglob('__pycache__')]"
	-uv run python -c "import pathlib; [p.unlink() for p in pathlib.Path('.').rglob('*.pyc')]"
	-rm -rf .pytest_cache .ruff_cache .mypy_cache

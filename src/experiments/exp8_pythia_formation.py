#!/usr/bin/env python3
"""Rung 1c: induction-head formation across Pythia-70m checkpoints (ADR-0037).

Every constant and both verdict rules are frozen in
`docs/adr/0037-pythia-induction-formation.md`, committed before this module.

Usage (optional `real` extra; downloads about 20 checkpoints on the first run):

    uv run --extra real python -m src.experiments.exp8_pythia_formation

Writes `results/pythia_formation.json`. Per-checkpoint rows are cached in
`checkpoints/pythia_formation.json`, so an interrupted run resumes.
"""

from __future__ import annotations

import argparse
import json
import logging
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch
from torch import nn

from src.experiments.exp7_gpt2_small import (
    MASS_THRESHOLD,
    N_SEQUENCES,
    SEEDS,
    icl_gain,
    induction_mass_matrix,
    induction_sequences,
)
from src.experiments.induction_detection import attention_patterns_for_inputs, head_masses
from src.experiments.induction_tasks import TASK_VARIABLE, TaskSpec, make_variable_tokens
from src.experiments.runner import aggregate_metrics
from src.results import ResultsManifest, count_parameters

logger = logging.getLogger(__name__)

# --- Frozen by ADR-0037 -------------------------------------------------------------
MODEL_NAME = "EleutherAI/pythia-70m-deduped"
CHECKPOINTS = (
    0, 1, 4, 16, 64, 128, 256, 512, 1000, 2000,
    3000, 4000, 5000, 6000, 8000, 11000, 16000, 33000, 66000, 143000,
)  # fmt: skip
TOKEN_LOW, TOKEN_SPAN = 100, 50000
CONTENT_RATIO = 0.5
MEASURES = ("periodic_mass", "content_mass", "icl_gain", "best_layer", "best_head")
CACHE_PATH = Path("checkpoints") / "pythia_formation.json"
CHUNK = 10  # sequences per forward pass: logits of 100 at once need about 2 GB


class NeoXAdapter(nn.Module):
    """The `model(x, record_attn=...)` protocol the repository's detectors already speak."""

    def __init__(self, hf: Any) -> None:
        super().__init__()
        self.hf = hf
        self.blocks = hf.gpt_neox.layers

    def forward(self, x: torch.Tensor, record_attn: bool = False) -> tuple[torch.Tensor, Any]:
        out = self.hf(x, output_attentions=record_attn, use_cache=False)
        return out.logits, list(out.attentions) if record_attn else None


def load_checkpoint(step: int) -> tuple[Any, str]:
    """(model in float32 eval mode, commit of the weights) for one training step.

    float32 is explicit: transformers 5 loads the stored dtype (float16 for Pythia), and the
    final checkpoint overflows to NaN in float16 (Kaggle run of 2026-12-10). The commit comes
    from the Hub, because `config._commit_hash` is not set by every transformers version.
    """
    from huggingface_hub import model_info
    from transformers import GPTNeoXForCausalLM  # optional `real` extra

    revision = f"step{step}"
    hf = GPTNeoXForCausalLM.from_pretrained(
        MODEL_NAME, revision=revision, attn_implementation="eager", dtype=torch.float32
    )
    return hf.eval(), str(model_info(MODEL_NAME, revision=revision).sha)


def measure(model: Any, seed: int, n: int = N_SEQUENCES) -> dict[str, float]:
    """The three ADR-0037 measures for one checkpoint and one sequence seed."""
    periodic = induction_sequences(seed, n=n, max_id=TOKEN_SPAN) + TOKEN_LOW
    matrix = induction_mass_matrix(model, periodic)
    layer, head = (int(i) for i in np.unravel_index(matrix.argmax(), matrix.shape))

    spec = TaskSpec.variable(vocab_size=TOKEN_SPAN)
    variable = torch.from_numpy(make_variable_tokens(spec, n, seed)) + TOKEN_LOW
    chunks = [attention_patterns_for_inputs(model, c) for c in torch.split(variable, CHUNK)]
    patterns = [torch.cat(layers) for layers in zip(*chunks)]
    content = head_masses(patterns, variable, spec.prefix_len, task=TASK_VARIABLE)["content"]

    chunked = torch.split(periodic, CHUNK)
    gains = [icl_gain(model, c) for c in chunked]
    return {
        "periodic_mass": float(matrix[layer, head]),
        "content_mass": float(content[layer][head]),
        # size-weighted mean over chunks, equal to one pass over all sequences
        "icl_gain": float(np.average(gains, weights=[len(c) for c in chunked])),
        "best_layer": float(layer),
        "best_head": float(head),
    }


def verdicts(rows: list[dict[str, float]]) -> tuple[int | None, bool, bool]:
    """(formation index into CHECKPOINTS, formation passes, content-based passes) for one seed."""
    formed = next(
        (i for i, r in enumerate(rows) if r["periodic_mass"] >= MASS_THRESHOLD), None
    )
    if formed is None:
        return None, False, False
    jump_end = int(np.argmax(np.diff([r["icl_gain"] for r in rows]))) + 1
    at = rows[formed]
    return (
        formed,
        abs(jump_end - formed) <= 1,
        at["content_mass"] >= CONTENT_RATIO * at["periodic_mass"],
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="first two checkpoints, no manifest")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    torch.set_grad_enabled(False)
    steps = CHECKPOINTS[:2] if args.dry_run else CHECKPOINTS
    cache: dict[str, Any] = (
        json.loads(CACHE_PATH.read_text(encoding="utf-8")) if CACHE_PATH.exists() else {}
    )
    n_parameters = 0
    t0 = time.monotonic()
    for step in steps:
        if str(step) in cache:
            continue
        hf, commit = load_checkpoint(step)
        model = NeoXAdapter(hf)
        cache[str(step)] = {
            "commit": commit,
            "n_parameters": count_parameters(model),
            "seeds": [measure(model, seed) for seed in SEEDS],
        }
        logger.info(f"step {step}: {cache[str(step)]['seeds'][0]}")
        if not args.dry_run:
            CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
            CACHE_PATH.write_text(json.dumps(cache), encoding="utf-8")
    if args.dry_run:
        return 0

    n_parameters = cache[str(CHECKPOINTS[-1])]["n_parameters"]
    per_seed = []
    for i, seed in enumerate(SEEDS):
        rows = [cache[str(s)]["seeds"][i] for s in CHECKPOINTS]
        formed, formation_ok, content_ok = verdicts(rows)
        flat = {f"step{s}_{k}": r[k] for s, r in zip(CHECKPOINTS, rows) for k in MEASURES}
        flat["formation_step"] = float(-1 if formed is None else CHECKPOINTS[formed])
        flat["formation_pass"] = float(formation_ok)
        flat["content_pass"] = float(content_ok)
        per_seed.append(flat)
        logger.info(
            f"seed {seed}: formation step {flat['formation_step']:.0f}, "
            f"formation {formation_ok}, content {content_ok}"
        )

    commits = ", ".join(f"step{s}={cache[str(s)]['commit'][:7]}" for s in CHECKPOINTS)
    ResultsManifest.from_run(
        experiment="pythia_formation",
        seeds=list(SEEDS),
        args={"model": MODEL_NAME, "adr": "0037", "checkpoints": list(CHECKPOINTS)},
        per_seed_metrics=per_seed,
        aggregate=aggregate_metrics(per_seed),
        wall_clock_seconds=time.monotonic() - t0,
        device="cpu",
        n_parameters=n_parameters,
        notes=f"weights commits: {commits}",
    ).save(Path("results") / "pythia_formation.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

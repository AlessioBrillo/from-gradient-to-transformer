#!/usr/bin/env python3
"""Rung 1c, causal test: ablate the Pythia-70m induction head (ADR-0039).

The heads, the data and the verdict rule are frozen in
`docs/adr/0039-pythia-induction-head-ablation.md`, committed before this module.

Usage (optional `real` extra; uses a GPU if there is one):

    uv run --extra real python -m src.experiments.exp9_pythia_ablation

Writes `results/pythia_ablation.json`.
"""

from __future__ import annotations

import argparse
import logging
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import numpy as np
import torch

from src.experiments.exp7_gpt2_small import (
    CONTROL_SEED,
    N_SEQUENCES,
    REFERENCE_SEEDS,
    SEEDS,
    icl_gain,
    induction_sequences,
    relative_drop,
)
from src.experiments.exp8_pythia_formation import (
    CHUNK,
    MODEL_NAME,
    TOKEN_LOW,
    TOKEN_SPAN,
    NeoXAdapter,
    load_checkpoint,
)
from src.experiments.runner import aggregate_metrics
from src.results import ResultsManifest, count_parameters

logger = logging.getLogger(__name__)

# --- Frozen by ADR-0039 -------------------------------------------------------------
HEADS: dict[int, tuple[int, int]] = {1000: (3, 6), 143000: (3, 1)}  # step -> (layer, head)
FALL_THRESHOLD = 0.10
N_CONTROLS = 20


def sequences(seed: int, n: int, device: str) -> torch.Tensor:
    return (induction_sequences(seed, n=n, max_id=TOKEN_SPAN) + TOKEN_LOW).to(device)


def gain(model: Any, tokens: torch.Tensor) -> float:
    """`icl_gain` in chunks (size-weighted, equal to one pass over all sequences).

    `model` is a `NeoXAdapter`; `icl_gain` is typed for `GPT2` and only calls `model(x)`.
    """
    chunks = torch.split(tokens, CHUNK)
    return float(np.average([icl_gain(model, c) for c in chunks], weights=[len(c) for c in chunks]))


def reference_means(model: NeoXAdapter, tokens: torch.Tensor) -> list[torch.Tensor]:
    """Per layer, the mean input of `attention.dense` at each position: (positions, d_model)."""
    totals: list[Any] = [0.0] * len(model.blocks)

    def capture(layer: int) -> Any:
        def hook(_module: Any, args: tuple[torch.Tensor, ...]) -> None:
            totals[layer] = totals[layer] + args[0].sum(dim=0)

        return hook

    handles = [
        block.attention.dense.register_forward_pre_hook(capture(i))
        for i, block in enumerate(model.blocks)
    ]
    try:
        for chunk in torch.split(tokens, CHUNK):
            model(chunk)
    finally:
        for handle in handles:
            handle.remove()
    return [total / len(tokens) for total in totals]


@contextmanager
def ablate_head(
    model: NeoXAdapter, layer: int, head: int, means: list[torch.Tensor] | None = None
) -> Iterator[None]:
    """Replace one head's slice of the `attention.dense` input with zero, or with its mean."""
    attention = model.blocks[layer].attention
    width = attention.head_size
    piece = slice(head * width, (head + 1) * width)

    def hook(_module: Any, args: tuple[torch.Tensor, ...]) -> tuple[torch.Tensor]:
        x = args[0].clone()
        x[..., piece] = 0.0 if means is None else means[layer][: x.shape[1], piece]
        return (x,)

    handle = attention.dense.register_forward_pre_hook(hook)
    try:
        yield
    finally:
        handle.remove()


def control_heads(tested: tuple[int, int], n_layers: int, n_heads: int) -> list[tuple[int, int]]:
    """`N_CONTROLS` distinct random heads, never the tested one."""
    pool = [(lay, h) for lay in range(n_layers) for h in range(n_heads) if (lay, h) != tested]
    rng = np.random.default_rng(CONTROL_SEED)
    return [pool[int(i)] for i in rng.choice(len(pool), size=N_CONTROLS, replace=False)]


def verdict(falls: list[float], control_p95s: list[float]) -> bool:
    """PASS iff the seed-averaged fall reaches the threshold and exceeds the controls.

    A non-finite input is a broken measurement, not a FAIL: it raises.
    """
    if not np.all(np.isfinite([*falls, *control_p95s])):
        raise ValueError(f"non-finite measurement: falls={falls}, controls={control_p95s}")
    fall = float(np.mean(falls))
    return fall >= FALL_THRESHOLD and fall > float(np.mean(control_p95s))


def measure(
    model: NeoXAdapter, tested: tuple[int, int], controls: list[tuple[int, int]], n: int
) -> list[dict[str, float]]:
    """One row per evaluation seed, for one checkpoint."""
    device = str(next(model.parameters()).device)
    reference = torch.cat([sequences(s, n, device) for s in REFERENCE_SEEDS])
    means = reference_means(model, reference)
    rows = []
    for seed in SEEDS:
        tokens = sequences(seed, n, device)
        base = gain(model, tokens)

        def ablated(head: tuple[int, int], mean: list[torch.Tensor] | None) -> float:
            with ablate_head(model, *head, means=mean):
                return gain(model, tokens)

        mean_ablated = ablated(tested, means)
        falls = [relative_drop(base, ablated(c, means)) for c in controls]
        rows.append(
            {
                "icl_gain": base,
                "icl_gain_mean_ablated": mean_ablated,
                "fall_mean": relative_drop(base, mean_ablated),
                "fall_zero": relative_drop(base, ablated(tested, None)),
                "control_p95": float(np.percentile(falls, 95)),
            }
        )
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="ten sequences, no manifest")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    torch.set_grad_enabled(False)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    n = 10 if args.dry_run else N_SEQUENCES
    per_seed: list[dict[str, float]] = [{} for _ in SEEDS]
    commits = []
    n_parameters = 0
    t0 = time.monotonic()
    for step, tested in HEADS.items():
        hf, commit = load_checkpoint(step)
        model = NeoXAdapter(hf.to(device))
        commits.append(f"step{step}={commit[:7]}")
        n_parameters = count_parameters(model)
        controls = control_heads(tested, hf.config.num_hidden_layers, hf.config.num_attention_heads)
        rows = measure(model, tested, controls, n)
        passed = verdict([r["fall_mean"] for r in rows], [r["control_p95"] for r in rows])
        logger.info(f"step {step} head L{tested[0]}H{tested[1]}: pass={passed} {rows}")
        for flat, row in zip(per_seed, rows):
            flat.update({f"step{step}_{k}": v for k, v in row.items()})
            flat[f"step{step}_pass"] = float(passed)  # one verdict per checkpoint
    if args.dry_run:
        return 0

    ResultsManifest.from_run(
        experiment="pythia_ablation",
        seeds=list(SEEDS),
        args={"model": MODEL_NAME, "adr": "0039", "heads": {str(s): h for s, h in HEADS.items()}},
        per_seed_metrics=per_seed,
        aggregate=aggregate_metrics(per_seed),
        wall_clock_seconds=time.monotonic() - t0,
        device=device,
        n_parameters=n_parameters,
        notes=f"weights commits: {', '.join(commits)}",
    ).save(Path("results") / "pythia_ablation.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

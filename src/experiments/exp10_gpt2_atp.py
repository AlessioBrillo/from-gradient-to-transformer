#!/usr/bin/env python3
"""Rung 6: attribution patching on GPT-2 small, checked against activation patching (ADR-0040).

For every head, AtP estimates the change of the IOI logit difference when the head's output
(before `c_proj`) is patched from the ABC-corrupted run into the clean run, as
`(z_corrupt - z_clean) . dLD/dz`. Activation patching measures the same change exactly, one
patched forward pass per head. The verdict compares the two rankings.

Usage (needs the optional `real` extra and a network on the first run):

    uv run --extra real python -m src.experiments.exp10_gpt2_atp

Writes `results/gpt2_atp.json`. With `--heads` it writes `results/gpt2_atp_heads.json` instead:
the same measures plus both values of every head, which `scripts/plot_gpt2_atp.py` draws.
"""

from __future__ import annotations

import argparse
import logging
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any, cast

import numpy as np
import torch

from src.experiments.exp7_gpt2_small import (
    MODEL_NAME,
    NAME_MOVERS,
    SEEDS,
    abc_corrupt,
    ioi_groups,
    rank_of,
    single_token_names,
    stage1,
)
from src.experiments.runner import aggregate_metrics
from src.models.gpt2 import GPT2, GPT2Block
from src.results import ResultsManifest, count_parameters

logger = logging.getLogger(__name__)

# --- Frozen by ADR-0040 (do not tune after seeing a result) -----------------------------
MIN_SPEARMAN = 0.6
TOP_K = 10
MIN_NAME_MOVERS_IN_TOP = 2
N_SIGN_CHECK = 20

Batch = tuple[torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor]  # clean, corrupt, io, s


def _c_proj(model: GPT2, layer: int) -> torch.nn.Linear:
    return cast(GPT2Block, model.blocks[layer]).attn.c_proj


@contextmanager
def _pre_hooks(
    model: GPT2, hook: Callable[[int, torch.Tensor], torch.Tensor | None]
) -> Iterator[None]:
    """Call `hook(layer, z)` on the input of every `c_proj`; `z` is `(batch, seq, d_model)`."""
    handles = [
        _c_proj(model, layer).register_forward_pre_hook(
            lambda _m, args, layer=layer: (
                None if (new := hook(layer, args[0])) is None else (new,)
            )
        )
        for layer in range(model.cfg.n_layers)
    ]
    try:
        yield
    finally:
        for h in handles:
            h.remove()


def mean_logit_diff(logits: torch.Tensor, io: torch.Tensor, s: torch.Tensor) -> torch.Tensor:
    last = logits[:, -1]
    return (last.gather(1, io[:, None]) - last.gather(1, s[:, None])).mean()


def head_outputs(model: GPT2, tokens: torch.Tensor) -> dict[int, torch.Tensor]:
    """The input of every `c_proj` (all heads concatenated), per layer."""
    out: dict[int, torch.Tensor] = {}

    def keep(layer: int, z: torch.Tensor) -> None:
        out[layer] = z.detach()

    with torch.no_grad(), _pre_hooks(model, keep):
        model(tokens)
    return out


def atp_scores(model: GPT2, batch: Batch) -> torch.Tensor:
    """`(layers, heads)` first-order estimate of `LD(patched) - LD(clean)`."""
    clean, corrupt, io, s = batch
    cfg = model.cfg
    z_corrupt = head_outputs(model, corrupt)
    z_clean: dict[int, torch.Tensor] = {}

    def keep(layer: int, z: torch.Tensor) -> None:
        z.retain_grad()
        z_clean[layer] = z

    # The weights are frozen, so the embedding output is made the root of the graph: every
    # head output downstream then requires grad, and the backward pass follows all paths.
    root = model.wte.register_forward_hook(lambda _m, _a, out: out.detach().requires_grad_())
    try:
        with torch.enable_grad(), _pre_hooks(model, keep):
            logits, _ = model(clean)
            mean_logit_diff(logits, io, s).backward()  # type: ignore[no-untyped-call]
    finally:
        root.remove()
    scores = torch.empty(cfg.n_layers, cfg.n_heads)
    for layer in range(cfg.n_layers):
        z = z_clean[layer]
        assert z.grad is not None
        prod = (z_corrupt[layer] - z.detach()) * z.grad
        scores[layer] = prod.view(*prod.shape[:2], cfg.n_heads, cfg.d_head).sum((0, 1, 3))
    return scores


def patching_effects(model: GPT2, batch: Batch) -> torch.Tensor:
    """`(layers, heads)` exact `LD(patched) - LD(clean)`, one forward pass per head."""
    clean, corrupt, io, s = batch
    cfg = model.cfg
    z_corrupt = head_outputs(model, corrupt)
    with torch.no_grad():
        base = mean_logit_diff(model(clean)[0], io, s)
    effects = torch.empty(cfg.n_layers, cfg.n_heads)
    for layer in range(cfg.n_layers):
        for head in range(cfg.n_heads):
            cols = slice(head * cfg.d_head, (head + 1) * cfg.d_head)

            def patch(lay: int, z: torch.Tensor, layer: int = layer) -> torch.Tensor | None:
                if lay != layer:
                    return None
                z = z.clone()
                z[..., cols] = z_corrupt[layer][..., cols]
                return z

            with torch.no_grad(), _pre_hooks(model, patch):
                effects[layer, head] = mean_logit_diff(model(clean)[0], io, s) - base
    return effects


def ioi_corrupted_batches(tokenizer: Any, names: list[str], seed: int) -> list[Batch]:
    name_ids = [tokenizer.encode(n)[0] for n in names]
    rng = np.random.default_rng(seed)
    return [
        (tokens, abc_corrupt(tokens, io, s, name_ids, rng), io, s)
        for tokens, io, s in ioi_groups(tokenizer, names, seed).values()
    ]


def weighted(per_batch: list[torch.Tensor], batches: list[Batch]) -> np.ndarray:
    """Mean over prompts of per-batch means (batches differ in size)."""
    sizes = [len(b[0]) for b in batches]
    total = sum(t * n for t, n in zip(per_batch, sizes))
    return cast(torch.Tensor, total / sum(sizes)).numpy().astype(np.float64)


def spearman(a: np.ndarray, b: np.ndarray) -> float:
    """Rank correlation; continuous scores, so ties are not handled."""
    ra, rb = (np.argsort(np.argsort(x)).astype(np.float64) for x in (a, b))
    return float(np.corrcoef(ra, rb)[0, 1])


def compare(atp: np.ndarray, patch: np.ndarray) -> dict[str, float]:
    """The ADR-0040 measures for one seed. Falls are `-effect`."""
    rho = spearman(atp.ravel(), patch.ravel())
    fall_atp, fall_patch = -atp, -patch

    def top(m: np.ndarray) -> set[int]:
        return {int(i) for i in np.argsort(-m.ravel())[:TOP_K]}

    biggest = np.argsort(-np.abs(patch.ravel()))[:N_SIGN_CHECK]
    metrics: dict[str, float] = {
        "spearman": rho,
        "top10_overlap": float(len(top(fall_atp) & top(fall_patch))),
        "sign_flips_top20": float(
            np.sum(np.sign(atp.ravel()[biggest]) != np.sign(patch.ravel()[biggest]))
        ),
    }
    in_top = 0
    for layer, head in NAME_MOVERS:
        r_atp, r_patch = rank_of(fall_atp, layer, head), rank_of(fall_patch, layer, head)
        metrics[f"atp_rank_{layer}_{head}"] = float(r_atp)
        metrics[f"patch_rank_{layer}_{head}"] = float(r_patch)
        in_top += r_atp <= TOP_K
    metrics["name_movers_in_atp_top10"] = float(in_top)
    return metrics


def verdict(rows: list[dict[str, float]]) -> bool:
    if not all(np.isfinite(v) for r in rows for v in r.values()):
        raise ValueError("a non-finite measurement is not a FAIL: the run is invalid")
    return bool(
        np.mean([r["spearman"] for r in rows]) >= MIN_SPEARMAN
        and np.mean([r["name_movers_in_atp_top10"] for r in rows]) >= MIN_NAME_MOVERS_IN_TOP
    )


def per_head(prefix: str, values: np.ndarray) -> dict[str, float]:
    return {f"{prefix}_{lay}_{head}": float(v) for (lay, head), v in np.ndenumerate(values)}


def run_seed(
    model: GPT2, tokenizer: Any, names: list[str], seed: int, heads: bool = False
) -> dict[str, float]:
    batches = ioi_corrupted_batches(tokenizer, names, seed)
    t0 = time.monotonic()
    atp = weighted([atp_scores(model, b) for b in batches], batches)
    t_atp = time.monotonic() - t0
    t0 = time.monotonic()
    patch = weighted([patching_effects(model, b) for b in batches], batches)
    t_patch = time.monotonic() - t0
    return {
        **compare(atp, patch),
        "seconds_atp": t_atp,
        "seconds_patching": t_patch,
        "cost_ratio": t_atp / t_patch,
        **({**per_head("atp", atp), **per_head("patch", patch)} if heads else {}),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default=MODEL_NAME)
    parser.add_argument("--dry-run", action="store_true", help="run, but write no manifest")
    parser.add_argument("--heads", action="store_true", help="also record every head's two values")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    from transformers import GPT2LMHeadModel, GPT2TokenizerFast  # optional `real` extra

    tokenizer = GPT2TokenizerFast.from_pretrained(args.model)
    reference = GPT2LMHeadModel.from_pretrained(
        args.model, attn_implementation="eager", dtype=torch.float32
    ).eval()
    from huggingface_hub import model_info

    revision = model_info(args.model).sha
    model = GPT2.from_pretrained(args.model)
    for p in model.parameters():
        p.requires_grad_(False)  # gradients flow to the activations only
    with torch.no_grad():
        m1, note1 = stage1(model, reference, tokenizer)
    if not m1["stage1_pass"]:
        logger.error(f"parity gate failed ({note1}): no result is reported")
        return 1
    names, _ = single_token_names(tokenizer)
    t0 = time.monotonic()
    rows = []
    for seed in SEEDS:
        rows.append(run_seed(model, tokenizer, names, seed, args.heads))
        logger.info(f"seed {seed}: spearman {rows[-1]['spearman']:.4f}")
    ok = verdict(rows)
    for row in rows:
        row["adr0040_pass"] = float(ok)  # one run-level verdict, repeated per seed
    logger.info(f"ADR-0040 verdict: {'PASS' if ok else 'FAIL'}")
    if args.dry_run:
        return 0
    aggregate = aggregate_metrics(rows)
    manifest = ResultsManifest.from_run(
        experiment="gpt2_atp_heads" if args.heads else "gpt2_atp",
        seeds=list(SEEDS),
        args={"model": args.model, "adr": "0040", "top_k": TOP_K, "min_spearman": MIN_SPEARMAN},
        per_seed_metrics=rows,
        aggregate=aggregate,
        wall_clock_seconds=time.monotonic() - t0,
        device=str(next(model.parameters()).device),
        n_parameters=count_parameters(model),
        notes=f"weights revision {revision}. Parity gate: {note1}",
    )
    path = Path("results") / f"{manifest.experiment}.json"
    manifest.save(path)
    logger.info(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

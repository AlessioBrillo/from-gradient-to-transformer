#!/usr/bin/env python3
"""Why L9H6 moves a name by its direct path and not under full patching (ADR-0042).

For a sender head the change of its contribution to the residual stream is followed three
ways: the whole network (total), straight to the logits (direct), and through one later head
at a time, sender -> receiver -> logits (indirect). The verdict asks whether Wang et al.'s
negative and backup name movers carry the difference between total and direct.

Usage (needs the optional `real` extra and a network on the first run):

    uv run --extra real python -m src.experiments.exp11_gpt2_l9h6

Writes `results/gpt2_l9h6_paths.json`.
"""

from __future__ import annotations

import argparse
import logging
import time
from pathlib import Path
from typing import Any, cast

import numpy as np
import torch

from src.experiments.exp7_gpt2_small import (
    MODEL_NAME,
    NEGATIVE_NAME_MOVERS,
    SEEDS,
    single_token_names,
    stage1,
)
from src.experiments.exp10_gpt2_atp import (
    Batch,
    _pre_hooks,
    head_outputs,
    ioi_corrupted_batches,
    mean_logit_diff,
    weighted,
)
from src.experiments.runner import aggregate_metrics
from src.models.gpt2 import GPT2, GPT2Block
from src.results import ResultsManifest, count_parameters

logger = logging.getLogger(__name__)

Head = tuple[int, int]

# --- Frozen by ADR-0042 (do not tune after seeing a result) -----------------------------
SENDER: Head = (9, 6)
COMPARISON_SENDERS: tuple[Head, ...] = ((9, 9), (10, 0))
# Wang et al.'s backup name movers in layers after the sender's.
BACKUP_NAME_MOVERS: tuple[Head, ...] = ((10, 1), (10, 2), (10, 6), (10, 10), (11, 2), (11, 9))
NAMED_RECEIVERS: tuple[Head, ...] = NEGATIVE_NAME_MOVERS + BACKUP_NAME_MOVERS
MIN_SHARE = 0.5
N_TOP_RECEIVERS = 5


def _w_o(model: GPT2, layer: int, head: int) -> torch.Tensor:
    """The `(d_model, d_head)` output matrix of one head."""
    d = model.cfg.d_head
    return cast(GPT2Block, model.blocks[layer]).attn.c_proj.weight[:, head * d : (head + 1) * d]


def path_effects(
    model: GPT2, batch: Batch, sender: Head, indirect_paths: bool = True
) -> tuple[torch.Tensor, torch.Tensor, dict[Head, torch.Tensor]]:
    """Total, direct and per-receiver indirect effects, each the mean over the batch."""
    clean, corrupt, io, s = batch
    cfg = model.cfg
    layer, head = sender
    cols = slice(head * cfg.d_head, (head + 1) * cfg.d_head)
    z_corrupt = head_outputs(model, corrupt)[layer]

    def patch(lay: int, z: torch.Tensor) -> torch.Tensor | None:
        if lay != layer:
            return None
        z = z.clone()
        z[..., cols] = z_corrupt[..., cols]
        return z

    with torch.no_grad():
        logits, cache = model(clean, cache={})
        assert cache is not None
        base = mean_logit_diff(logits, io, s)
        with _pre_hooks(model, patch):
            total = mean_logit_diff(model(clean)[0], io, s) - base

        # The sender's change of the residual stream, at every position.
        dz = z_corrupt[..., cols] - head_outputs(model, clean)[layer][..., cols]
        delta = dz @ _w_o(model, layer, head).T  # (batch, seq, d_model)
        resid = cache[f"blocks.{cfg.n_layers - 1}.resid_post"][:, -1]
        direction = model.wte.weight[io] - model.wte.weight[s]

        def effect(change: torch.Tensor) -> torch.Tensor:
            moved: torch.Tensor = (model.ln_f(resid + change) * direction).sum(-1).mean()
            clean_ld: torch.Tensor = (model.ln_f(resid) * direction).sum(-1).mean()
            return moved - clean_ld

        direct = effect(delta[:, -1])
        indirect: dict[Head, torch.Tensor] = {}
        for lay in range(layer + 1, cfg.n_layers if indirect_paths else 0):
            block = cast(GPT2Block, model.blocks[lay])
            patched: dict[str, torch.Tensor] = {}
            block.attn(block.ln_1(cache[f"blocks.{lay}.resid_pre"] + delta), patched, "r")
            moved = patched["r.attn.z"][:, :, -1] - cache[f"blocks.{lay}.attn.z"][:, :, -1]
            for h in range(cfg.n_heads):
                indirect[(lay, h)] = effect(moved[:, h] @ _w_o(model, lay, h).T)
    return total, direct, indirect


def measure(model: GPT2, batches: list[Batch], sender: Head) -> dict[str, float]:
    """The ADR-0042 quantities of one sender over one seed's batches."""
    rows = [path_effects(model, b, sender) for b in batches]
    total = float(weighted([r[0] for r in rows], batches))
    direct = float(weighted([r[1] for r in rows], batches))
    indirect = {
        key: float(weighted([r[2][key] for r in rows], batches)) for key in rows[0][2]
    }
    tag = f"L{sender[0]}H{sender[1]}"
    metrics = {
        f"{tag}_total": total,
        f"{tag}_direct": direct,
        f"{tag}_indirect_named": sum(v for k, v in indirect.items() if k in NAMED_RECEIVERS),
        f"{tag}_indirect_all": sum(indirect.values()),
        f"{tag}_remainder": total - direct - sum(indirect.values()),
    }
    metrics.update({f"{tag}_via_L{lay}H{h}": v for (lay, h), v in indirect.items()})
    return metrics


def top_receivers(rows: list[dict[str, float]], sender: Head) -> list[tuple[str, float]]:
    """The receivers with the largest mean indirect effect by magnitude."""
    prefix = f"L{sender[0]}H{sender[1]}_via_"
    means = {
        k.removeprefix(prefix): float(np.mean([r[k] for r in rows]))
        for k in rows[0]
        if k.startswith(prefix)
    }
    return sorted(means.items(), key=lambda kv: -abs(kv[1]))[:N_TOP_RECEIVERS]


def verdict(rows: list[dict[str, float]]) -> bool:
    """PASS if the named receivers carry at least half of `total - direct`, same sign."""
    if not all(np.isfinite(v) for r in rows for v in r.values()):
        raise ValueError("a non-finite measurement is not a FAIL: the run is invalid")
    tag = f"L{SENDER[0]}H{SENDER[1]}"
    named = float(np.mean([r[f"{tag}_indirect_named"] for r in rows]))
    gap = float(np.mean([r[f"{tag}_total"] - r[f"{tag}_direct"] for r in rows]))
    return bool(named * gap > 0 and abs(named) >= MIN_SHARE * abs(gap))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default=MODEL_NAME)
    parser.add_argument("--dry-run", action="store_true", help="run, but write no manifest")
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
        p.requires_grad_(False)
    with torch.no_grad():
        m1, note1 = stage1(model, reference, tokenizer)
    if not m1["stage1_pass"]:
        logger.error(f"parity gate failed ({note1}): no result is reported")
        return 1
    names, _ = single_token_names(tokenizer)
    t0 = time.monotonic()
    rows = []
    for seed in SEEDS:
        batches = ioi_corrupted_batches(tokenizer, names, seed)
        row: dict[str, float] = {}
        for sender in (SENDER, *COMPARISON_SENDERS):
            row.update(measure(model, batches, sender))
        rows.append(row)
        logger.info(
            f"seed {seed}: total {row['L9H6_total']:+.3f} direct {row['L9H6_direct']:+.3f} "
            f"named {row['L9H6_indirect_named']:+.3f}"
        )
    ok = verdict(rows)
    for row in rows:
        row["adr0042_pass"] = float(ok)  # one run-level verdict, repeated per seed
    logger.info(f"ADR-0042 verdict: {'PASS' if ok else 'FAIL'}")
    top: dict[str, Any] = dict(top_receivers(rows, SENDER))
    logger.info(f"largest receivers of L9H6: {top}")
    if args.dry_run:
        return 0
    manifest = ResultsManifest.from_run(
        experiment="gpt2_l9h6_paths",
        seeds=list(SEEDS),
        args={"model": args.model, "adr": "0042", "min_share": MIN_SHARE},
        per_seed_metrics=rows,
        aggregate=aggregate_metrics(rows),
        wall_clock_seconds=time.monotonic() - t0,
        device=str(next(model.parameters()).device),
        n_parameters=count_parameters(model),
        notes=f"weights revision {revision}. Parity gate: {note1}. "
        f"Largest L9H6 receivers: {top}",
    )
    path = Path("results") / f"{manifest.experiment}.json"
    manifest.save(path)
    logger.info(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

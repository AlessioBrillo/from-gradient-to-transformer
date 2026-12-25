"""Rung 7: which later components hide the name movers' direct effect? (ADR-0054)

The split, the gate and the verdict were fixed in the ADR before this code was written.

    uv run --extra real python -m src.experiments.exp15_repair_sources
"""

from __future__ import annotations

import logging
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch

from src.experiments.exp7_gpt2_small import (
    MODEL_NAME,
    NAME_MOVERS,
    single_token_names,
    stage1,
)
from src.experiments.exp10_gpt2_atp import (
    Batch,
    _pre_hooks,
    head_outputs,
    ioi_corrupted_batches,
    weighted,
)
from src.experiments.exp11_gpt2_l9h6 import NAMED_RECEIVERS, Head
from src.experiments.runner import aggregate_metrics
from src.models.gpt2 import GPT2
from src.results import ResultsManifest, count_parameters

logger = logging.getLogger(__name__)

# --- Frozen by ADR-0054 ------------------------------------------------------------------
SEEDS, CONTROL_SEED, N_CONTROLS, CONTROL_LAYERS = (6, 7, 8), 0, 12, (9, 10)
MIN_HIDDEN, MIN_HEADS_PART, GATE_ERROR = 0.5, 0.5, 1e-3
PARTS = ("D", "H", "M", "S")
Split = dict[str, torch.Tensor]


@torch.no_grad()
def split_effects(model: GPT2, batch: Batch, senders: list[Head]) -> dict[Head, Split]:
    """`total` and its exact parts D, H, M and S for each sender, as means over the batch."""
    clean, corrupt, io, s = batch
    d_head, n_layers = model.cfg.d_head, model.cfg.n_layers
    ln, direction = model.ln_f, model.wte.weight[io] - model.wte.weight[s]
    weight = ln.weight * direction
    weight = weight - weight.mean(-1, keepdim=True)  # the LayerNorm's centring, moved here
    corrupted = head_outputs(model, corrupt)

    def scale(resid: torch.Tensor) -> torch.Tensor:
        return (resid.var(-1, unbiased=False) + ln.eps).sqrt()

    def run() -> dict[str, torch.Tensor]:
        cache: dict[str, torch.Tensor] = {}
        logits = model(clean, cache=cache)[0][:, -1]
        cache["ld"] = (logits.gather(1, io[:, None]) - logits.gather(1, s[:, None]))[:, 0]
        return cache

    base = run()
    last = f"blocks.{n_layers - 1}.resid_post"
    sigma = scale(base[last][:, -1])
    out: dict[Head, Split] = {}
    for layer, head in senders:
        columns = slice(head * d_head, (head + 1) * d_head)

        def patch(at: int, z: torch.Tensor) -> torch.Tensor | None:
            if at != layer:
                return None
            z = z.clone()
            z[..., columns] = corrupted[layer][..., columns]
            return z

        with _pre_hooks(model, patch):
            moved = run()

        def change(name: str) -> torch.Tensor:
            return moved[name][:, -1] - base[name][:, -1]

        def read(delta: torch.Tensor) -> torch.Tensor:
            return (delta * weight).sum(-1) / sigma

        # The sender's block writes only the sender's change between resid_pre and resid_mid.
        sender = change(f"blocks.{layer}.resid_mid") - change(f"blocks.{layer}.resid_pre")
        heads = sum((change(f"blocks.{i}.resid_mid") - change(f"blocks.{i}.resid_pre")
                     for i in range(layer + 1, n_layers)), torch.zeros_like(sender))
        mlps = sum((change(f"blocks.{i}.resid_post") - change(f"blocks.{i}.resid_mid")
                    for i in range(layer, n_layers)), torch.zeros_like(sender))
        patched = moved[last][:, -1]
        rescale = (patched * weight).sum(-1) * (1 / scale(patched) - 1 / sigma)
        out[(layer, head)] = {
            "total": (moved["ld"] - base["ld"]).mean(), "D": read(sender).mean(),
            "H": read(heads).mean(), "M": read(mlps).mean(), "S": rescale.mean()}
    return out


def tag(head: Head) -> str:
    return f"L{head[0]}H{head[1]}"


def hidden(row: dict[str, float], heads: list[Head]) -> dict[str, float]:
    """c_H, c_M, c_S and their sum: how much of the direct effect each source hides."""
    size = sum(abs(row[f"{tag(h)}_D"]) for h in heads)
    sign = {h: np.sign(row[f"{tag(h)}_D"]) for h in heads}
    parts = {f"c_{x}": -sum(sign[h] * row[f"{tag(h)}_{x}"] for h in heads) / size for x in "HMS"}
    return {**{k: float(v) for k, v in parts.items()}, "c": float(sum(parts.values()))}


def heads_hide_it(c: dict[str, float]) -> bool:
    return c["c"] >= MIN_HIDDEN and c["c_H"] >= MIN_HEADS_PART * c["c"]


def measure(model: GPT2, batches: list[Batch], heads: list[Head]) -> dict[str, float]:
    """The split of every head over one seed's batches, after the exactness gate."""
    per_batch = [split_effects(model, b, heads) for b in batches]
    row: dict[str, float] = {}
    for h in heads:
        for name in ("total", *PARTS):
            row[f"{tag(h)}_{name}"] = float(weighted([e[h][name] for e in per_batch], batches))
        worst = max(abs(float(e[h]["total"] - sum(e[h][p] for p in PARTS))) for e in per_batch)
        if worst > GATE_ERROR:
            raise SystemExit(f"instrument gate failed: {tag(h)} leaves a remainder of {worst:.1e}")
    return row


def strongest_unnamed(row: dict[str, float], heads: list[Head]) -> list[Head]:
    return sorted(heads, key=lambda h: -abs(row[f"{tag(h)}_D"]))[:N_CONTROLS]


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    from huggingface_hub import model_info
    from transformers import GPT2LMHeadModel, GPT2TokenizerFast  # optional `real` extra

    tokenizer: Any = GPT2TokenizerFast.from_pretrained(MODEL_NAME)
    reference = GPT2LMHeadModel.from_pretrained(
        MODEL_NAME, attn_implementation="eager", dtype=torch.float32).eval()
    revision = model_info(MODEL_NAME).sha
    model = GPT2.from_pretrained(MODEL_NAME)
    with torch.no_grad():
        parity, note = stage1(model, reference, tokenizer)
    if not parity["stage1_pass"]:
        raise SystemExit(f"parity gate failed ({note}): no result is reported")
    names, _ = single_token_names(tokenizer)
    movers, start = list(NAME_MOVERS), time.monotonic()
    unnamed = [(layer, h) for layer in CONTROL_LAYERS for h in range(model.cfg.n_heads)
               if (layer, h) not in NAME_MOVERS and (layer, h) not in NAMED_RECEIVERS]
    choice = measure(model, ioi_corrupted_batches(tokenizer, names, CONTROL_SEED), unnamed)
    controls = strongest_unnamed(choice, unnamed)
    logger.info(f"controls: {[tag(h) for h in controls]}")
    rows = []
    for seed in SEEDS:
        batches = ioi_corrupted_batches(tokenizer, names, seed)
        rows.append(measure(model, batches, [*movers, *controls]))
        logger.info(f"seed {seed}: {hidden(rows[-1], movers)}")
    pooled = {k: float(np.mean([r[k] for r in rows])) for k in rows[0]}
    overall = hidden(pooled, movers)
    passed = heads_hide_it(overall) and all(heads_hide_it(hidden(r, movers)) for r in rows)
    for row in rows:
        row.update(hidden(row, movers))
        row.update({f"controls_{k}": v for k, v in hidden(row, controls).items()})
        for h in movers:
            row.update({f"{tag(h)}_{k}": v for k, v in hidden(row, [h]).items()})
        row["adr0054_pass"] = float(passed)
    logger.info(f"pooled {overall}: ADR-0054 {'PASS' if passed else 'FAIL'}")
    ResultsManifest.from_run(
        experiment="gpt2_repair_sources", seeds=list(SEEDS),
        args={"model": MODEL_NAME, "adr": "0054", "controls": [list(h) for h in controls]},
        per_seed_metrics=rows, aggregate=aggregate_metrics(rows),
        wall_clock_seconds=time.monotonic() - start, device="cpu",
        n_parameters=count_parameters(model),
        notes=f"weights revision {revision}. Parity gate: {note}. Pooled over seeds: {overall}. "
              f"ADR-0054 {'PASS' if passed else 'FAIL'}",
    ).save(Path("results/gpt2_repair_sources.json"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

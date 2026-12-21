"""Rung 7: is the name movers' direct effect compensated downstream? (ADR-0046)

The group, the controls, the statistic and the verdict rule were fixed in the ADR before this
code was written.

    uv run --extra real python -m src.experiments.exp12_selfrepair
"""

from __future__ import annotations

import logging
import time
from pathlib import Path

import numpy as np
import torch

from src.experiments.exp7_gpt2_small import (
    MODEL_NAME,
    NAME_MOVERS,
    SEEDS,
    single_token_names,
    stage1,
)
from src.experiments.exp10_gpt2_atp import ioi_corrupted_batches, weighted
from src.experiments.exp11_gpt2_l9h6 import NAMED_RECEIVERS, Head, path_effects
from src.experiments.runner import aggregate_metrics
from src.models.gpt2 import GPT2
from src.results import ResultsManifest, count_parameters

logger = logging.getLogger(__name__)

# --- Frozen by ADR-0046 ------------------------------------------------------------------
MIN_SHARE, MIN_MARGIN, N_CONTROLS = 0.5, 0.25, 12


def control_heads() -> list[Head]:
    """12 heads of layers 9 and 10, never a name mover or a named receiver of ADR-0042."""
    pool = [(layer, h) for layer in (9, 10) for h in range(12)
            if (layer, h) not in NAME_MOVERS and (layer, h) not in NAMED_RECEIVERS]
    rng = np.random.default_rng(0)
    return [pool[i] for i in sorted(rng.choice(len(pool), N_CONTROLS, replace=False))]


def share(direct: list[float], total: list[float]) -> float:
    """f = sum(direct - total) / sum(|direct|): the share of the direct effect the network hides."""
    return float(sum(d - t for d, t in zip(direct, total)) / sum(abs(d) for d in direct))


def verdict(f_movers: float, f_controls: float) -> bool:
    return f_movers >= MIN_SHARE and f_movers - f_controls >= MIN_MARGIN


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    from transformers import GPT2LMHeadModel, GPT2TokenizerFast  # optional `real` extra

    tokenizer = GPT2TokenizerFast.from_pretrained(MODEL_NAME)
    reference = GPT2LMHeadModel.from_pretrained(
        MODEL_NAME, attn_implementation="eager", dtype=torch.float32).eval()
    from huggingface_hub import model_info

    revision = model_info(MODEL_NAME).sha
    model = GPT2.from_pretrained(MODEL_NAME)
    for p in model.parameters():
        p.requires_grad_(False)
    with torch.no_grad():
        m1, note1 = stage1(model, reference, tokenizer)
    if not m1["stage1_pass"]:
        logger.error(f"parity gate failed ({note1}): no result is reported")
        return 1
    names, _ = single_token_names(tokenizer)
    controls, start, rows = control_heads(), time.monotonic(), []
    for seed in SEEDS:
        batches = ioi_corrupted_batches(tokenizer, names, seed)
        row: dict[str, float] = {}
        for head in (*NAME_MOVERS, *controls):
            effects = [path_effects(model, b, head, indirect_paths=False) for b in batches]
            tag = f"L{head[0]}H{head[1]}"
            row[f"{tag}_total"] = float(weighted([e[0] for e in effects], batches))
            row[f"{tag}_direct"] = float(weighted([e[1] for e in effects], batches))
        rows.append(row)
        logger.info(f"seed {seed} done")

    def group_share(heads: list[Head] | tuple[Head, ...]) -> float:
        tags = [f"L{layer}H{h}" for layer, h in heads]
        return share([float(np.mean([r[f"{t}_direct"] for r in rows])) for t in tags],
                     [float(np.mean([r[f"{t}_total"] for r in rows])) for t in tags])

    f_movers, f_controls = group_share(NAME_MOVERS), group_share(controls)
    ok = verdict(f_movers, f_controls)
    for row in rows:
        row.update(f_name_movers=f_movers, f_controls=f_controls, adr0046_pass=float(ok))
    logger.info(f"f(name movers) {f_movers:+.3f}  f(controls) {f_controls:+.3f}  "
                f"ADR-0046 {'PASS' if ok else 'FAIL'}")
    ResultsManifest.from_run(
        experiment="gpt2_selfrepair", seeds=list(SEEDS),
        args={"model": MODEL_NAME, "adr": "0046", "controls": [list(c) for c in controls]},
        per_seed_metrics=rows, aggregate=aggregate_metrics(rows),
        wall_clock_seconds=time.monotonic() - start,
        device=str(next(model.parameters()).device), n_parameters=count_parameters(model),
        notes=f"weights revision {revision}. Parity gate: {note1}.",
    ).save(Path("results") / "gpt2_selfrepair.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

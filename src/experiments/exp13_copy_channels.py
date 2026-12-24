"""Rung 1b: which input of layer 2 carries the content-based copy? (ADR-0051)

The measure, the labels and the two verdicts were fixed in the ADR before this code was written.

    uv run python -m src.experiments.exp13_copy_channels
"""

from __future__ import annotations

import json
import logging
import time
from pathlib import Path
from typing import Any

import torch

from src.experiments.induction_tasks import TASK_VARIABLE, TaskSpec, make_task_batch
from src.experiments.runner import aggregate_metrics
from src.models.attention_only_transformer import AttentionOnlyTransformer
from src.results import ResultsManifest, count_parameters

logger = logging.getLogger(__name__)

# --- Frozen by ADR-0051 ------------------------------------------------------------------
CKPT = Path("results/remote/induction-content-v2/output/repo/checkpoints/induction_content")
SEEDS, DATA_SEED, N_SEQUENCES = (0, 1, 2), 1051, 1024
SUFFICIENT, NECESSARY = 0.9, 0.5
PREDICTED = {0: "relay", 1: "relay", 2: "pointer"}
SPEC = TaskSpec(name=TASK_VARIABLE, vocab_size=256, seq_len=64, prefix_ratio=0.5, key_len=36,
                copy_blocks=4, copy_block_len=5)
CHANNELS = "QKVD"  # layer 2's query, key and value inputs, and the direct path to the logits


def split_logits(
    model: AttentionOnlyTransformer, x: torch.Tensor, keep: str, resample: bool = False
) -> torch.Tensor:
    """Logits with layer 1's output kept in the channels `keep` and its batch mean elsewhere.

    With `resample`, "elsewhere" gets the output of the next sequence of the batch instead.
    """
    first: Any = model.blocks[0]
    second: Any = model.blocks[1]
    embedded = model.embed(x) + model.pos_embed(torch.arange(x.shape[1], device=x.device))
    real = first(embedded)
    written_by_1 = real - embedded
    other = embedded + (
        written_by_1.roll(1, 0) if resample else written_by_1.mean(dim=0, keepdim=True)
    )
    q, k, v, direct = (real if c in keep else other for c in CHANNELS)
    b, s, d = x.shape[0], x.shape[1], embedded.shape[-1]

    def heads(weight: torch.nn.Linear, h: torch.Tensor) -> torch.Tensor:
        out: torch.Tensor = weight(second.ln(h))
        return out.view(b, s, second.n_heads, second.d_head).transpose(1, 2)

    scores = heads(second.W_Q, q) @ heads(second.W_K, k).transpose(-2, -1) / second.d_head**0.5
    causal = torch.triu(torch.full((s, s), float("-inf"), device=x.device), diagonal=1)
    out = (scores + causal).softmax(dim=-1) @ heads(second.W_V, v)
    written = second.W_O(out.transpose(1, 2).reshape(b, s, d))
    logits: torch.Tensor = model.unembed(model.ln_final(direct + written))
    return logits


def label(m: dict[str, float]) -> str:
    """pointer, relay or neither, by the ADR-0051 rule."""
    pointer = m["keep_Q"] >= SUFFICIENT and m["drop_Q"] <= NECESSARY
    relay = m["keep_KV"] >= SUFFICIENT and max(m["drop_K"], m["drop_V"]) <= NECESSARY
    return "neither" if pointer == relay else ("pointer" if pointer else "relay")


@torch.no_grad()
def measure(model: AttentionOnlyTransformer, n_sequences: int = N_SEQUENCES) -> dict[str, float]:
    batch = make_task_batch(SPEC, n_sequences, DATA_SEED)
    x = batch.tokens[:, :-1]
    rows, pos = torch.nonzero(batch.copy_mask[:, :-1], as_tuple=True)
    answers = batch.tokens[rows, pos + 1]

    def accuracy(keep: str) -> float:
        predicted = split_logits(model, x, keep)[rows, pos].argmax(-1)
        return float((predicted == answers).double().mean())

    out = {"gate_max_error": float((split_logits(model, x, CHANNELS) - model(x)[0]).abs().max()),
           "copy_accuracy": accuracy(CHANNELS), "keep_none": accuracy("")}
    for kept in ("Q", "K", "V", "KV"):
        out[f"keep_{kept}"] = accuracy(kept)
    for dropped in CHANNELS:
        out[f"drop_{dropped}"] = accuracy(CHANNELS.replace(dropped, ""))
    return out


def load(path: Path) -> AttentionOnlyTransformer:
    model = AttentionOnlyTransformer(SPEC.vocab_size, 64, 2, 4, SPEC.seq_len)
    model.load_state_dict(torch.load(path, map_location="cpu", weights_only=False)["model"])
    return model.eval()


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    if not CKPT.is_dir():
        raise SystemExit(f"{CKPT} is missing: downloaded data, see docs/agents/gpu-runs.md")
    record = json.loads(Path("results/induction_content.json").read_text(encoding="utf-8"))
    published = dict(zip(record["seeds"], record["per_seed_metrics"]))
    start, rows, labels, model = time.monotonic(), [], {}, None
    for seed in SEEDS:
        model = load(CKPT / f"exp1_checkpoint_seed{seed}.pt")
        row = measure(model)
        drift = abs(row["copy_accuracy"] - published[seed]["copy_accuracy"])
        if row["gate_max_error"] > 1e-4 or drift > 0.01:
            logger.error(f"instrument gate failed on seed {seed}: {row}; no verdict")
            return 1
        labels[seed] = label(row)
        row.update(is_pointer=float(labels[seed] == "pointer"),
                   is_relay=float(labels[seed] == "relay"))
        rows.append(row)
        logger.info(f"seed {seed}: {labels[seed]} {row}")
    account, predicted = "neither" not in labels.values(), labels == PREDICTED
    for row in rows:
        row.update(account_pass=float(account), prediction_pass=float(predicted))
    assert model is not None
    ResultsManifest.from_run(
        experiment="copy_channels", seeds=list(SEEDS),
        args={"adr": "0051", "data_seed": DATA_SEED, "n_sequences": N_SEQUENCES,
              "checkpoints": CKPT.as_posix(), "source_git_sha": record["git_sha"]},
        per_seed_metrics=rows, aggregate=aggregate_metrics(rows),
        wall_clock_seconds=time.monotonic() - start, device="cpu",
        n_parameters=count_parameters(model),
        notes=f"ADR-0051 account {'PASS' if account else 'FAIL'}; "
              f"prediction {'PASS' if predicted else 'FAIL'}; labels {labels}",
    ).save(Path("results/copy_channels.json"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

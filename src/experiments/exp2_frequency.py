"""Rung 2: are the key Fourier frequencies sufficient and necessary for the answer?

Descriptive, not pre-registered: the numbers were seen on these checkpoints on 2026-12-23, when an
audit found that the paper's text contradicted its own ablation figure. No training happens here.

A frequency k means the conjugate pair (k, P-k) of the token embedding. The constant term is kept.

    uv run python -m src.experiments.exp2_frequency
"""

from __future__ import annotations

import itertools
import json
import logging
import time
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import torch

from src.experiments.exp2_grokking import fourier_energy_sparsity, make_modular_addition_data
from src.experiments.runner import aggregate_metrics
from src.models.one_layer_transformer import OneLayerTransformer
from src.results import ResultsManifest, count_parameters

logger = logging.getLogger(__name__)

CKPT = Path("results/remote/grokking-p113/output2/repo/checkpoints")
PROTOCOLS, SEEDS, MODULUS, TRAIN_FRACTION = ("nanda", "repo"), (0, 1, 2), 113, 0.3
EXPLORER = Path("portfolio/explorer/grokking.json")
MAX_KEPT = 20


def filter_embedding(embed: torch.Tensor, frequencies: Sequence[int]) -> torch.Tensor:
    """`embed` (P, d) with only the constant term and the conjugate pairs of `frequencies`."""
    p = embed.shape[0]
    mask = torch.zeros(p, 1)
    mask[[0, *frequencies, *((p - k) % p for k in frequencies)]] = 1.0
    out: torch.Tensor = torch.fft.ifft(torch.fft.fft(embed, dim=0) * mask, dim=0).real
    return out


@torch.no_grad()
def accuracy(
    model: OneLayerTransformer, pairs: torch.Tensor, frequencies: Sequence[int] | None
) -> float:
    """Accuracy on `pairs`, with the embedding filtered to `frequencies` (None = untouched)."""
    original = model.embed.weight.data
    if frequencies is not None:
        model.embed.weight.data = filter_embedding(original, frequencies)
    try:
        predicted = model(pairs)[0].argmax(dim=-1)
    finally:
        model.embed.weight.data = original
    return float((predicted == pairs.sum(dim=1) % model.modulus).double().mean())


def load(path: Path) -> OneLayerTransformer:
    state: dict[str, Any] = torch.load(path, map_location="cpu", weights_only=False)["model"]
    model = OneLayerTransformer(128, 512, 4, MODULUS, use_layernorm="ln1.weight" in state)
    model.load_state_dict(state)
    return model.eval()


def analyse(
    model: OneLayerTransformer, pairs: torch.Tensor
) -> tuple[dict[str, float], list[int], list[int]]:
    """(metrics, frequencies by energy, key frequencies): the keys hold 90% of the energy."""
    energy = fourier_energy_sparsity(model.embed.weight.data, model.modulus)
    order = (torch.tensor(energy["energy_per_freq"]).argsort(descending=True) + 1).tolist()
    keys, rest = order[: energy["k_energy_90"]], order[energy["k_energy_90"] :]
    return {
        "full": accuracy(model, pairs, None),
        "n_key": float(len(keys)),
        "keep_key": accuracy(model, pairs, keys),
        "drop_key": accuracy(model, pairs, rest),
        "keep_top20": accuracy(model, pairs, order[:MAX_KEPT]),
        "drop_top1": accuracy(model, pairs, order[1:]),
    }, order, keys


def subsets(model: OneLayerTransformer, pairs: torch.Tensor, keys: list[int]) -> list[float]:
    """Accuracy with every subset of the keys kept; bit i of the index is `keys[i]`."""
    out = [0.0] * 2 ** len(keys)
    for bits in itertools.product((0, 1), repeat=len(keys)):
        index = sum(b << i for i, b in enumerate(bits))
        out[index] = round(accuracy(model, pairs, [k for k, b in zip(keys, bits) if b]), 4)
    return out


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    if not CKPT.is_dir():
        raise SystemExit(f"{CKPT} is missing: downloaded data, see docs/agents/gpu-runs.md")
    start, rows, explorer, n_parameters = time.monotonic(), [], [], 0
    for seed in SEEDS:
        pairs = make_modular_addition_data(MODULUS, TRAIN_FRACTION, seed)[1].tensors[0]
        row: dict[str, float] = {}
        for protocol in PROTOCOLS:
            model = load(CKPT / protocol / f"exp2_checkpoint_seed{seed}.pt")
            metrics, order, keys = analyse(model, pairs)
            row.update({f"{protocol}_{name}": value for name, value in metrics.items()})
            if protocol == "nanda":
                n_parameters = count_parameters(model)
                energy = fourier_energy_sparsity(model.embed.weight.data, MODULUS)
                share = energy["energy_per_freq"] / energy["energy_per_freq"].sum()
                explorer.append({
                    "seed": seed, "keys": keys, "energy": [round(float(e), 4) for e in share],
                    "subsets": subsets(model, pairs, keys),
                    "others_only": round(metrics["drop_key"], 4),
                    "full": round(metrics["full"], 4)})
        rows.append(row)
        logger.info(f"seed {seed}: {row}")
    ResultsManifest.from_run(
        experiment="grokking_key_frequencies", seeds=list(SEEDS),
        args={"modulus": MODULUS, "train_fraction": TRAIN_FRACTION, "checkpoints": CKPT.as_posix(),
              "protocols": list(PROTOCOLS)},
        per_seed_metrics=rows, aggregate=aggregate_metrics(rows),
        wall_clock_seconds=time.monotonic() - start, device="cpu", n_parameters=n_parameters,
        notes="Descriptive: not pre-registered, held-out equations only, no training.",
    ).save(Path("results/grokking_key_frequencies.json"))
    # After the record: writing a tracked file first would mark the tree dirty.
    EXPLORER.write_text(json.dumps({"modulus": MODULUS, "models": explorer}), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

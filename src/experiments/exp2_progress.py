"""Rung 2: restricted and excluded loss during grokking (ADR-0044).

The measures and the verdict rule were fixed in the ADR before this code was written.

    uv run python -m src.experiments.exp2_progress                 # all seeds, writes the record
    uv run python -m src.experiments.exp2_progress --seed 1        # one seed, cached

Seeds are independent, so they can run as separate processes with ``--seed``; the call without
it then reads their cached results from ``checkpoints/grokking_progress/``.
"""

from __future__ import annotations

import argparse
import json
import logging
import math
import time
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import torch
from torch.nn import functional

from src.experiments import exp2_grokking as exp2
from src.experiments.runner import aggregate_metrics
from src.reproducibility import set_seed
from src.results import ResultsManifest, count_parameters

logger = logging.getLogger(__name__)

MODULUS, EPOCHS, EVERY, SEEDS = 113, 15000, 100, (0, 1, 2)
CACHE = Path("checkpoints/grokking_progress")


def key_projection(logits: torch.Tensor, modulus: int, keys: Sequence[int]) -> torch.Tensor:
    """The part of (P², P) logits spanned by cos and sin of 2πk(a+b)/P for the key k.

    Rows are the inputs in (a, b) order, a * P + b. Each column (output class) is projected on
    its own; the basis vectors are orthogonal and have squared norm P²/2.
    """
    a = torch.arange(modulus).repeat_interleave(modulus)
    b = torch.arange(modulus).repeat(modulus)
    angles = 2 * math.pi * ((a + b) % modulus)[:, None].double() * torch.tensor(keys) / modulus
    basis = torch.cat([angles.cos(), angles.sin()], dim=1)
    return (basis @ (basis.T @ logits.double()) / (modulus**2 / 2)).to(logits.dtype)


def progress_losses(
    logits: torch.Tensor,
    modulus: int,
    keys: Sequence[int],
    train_index: torch.Tensor,
    val_index: torch.Tensor,
) -> dict[str, float]:
    """Plain, restricted (validation) and excluded (training) losses of one snapshot."""
    target = (torch.arange(modulus**2) // modulus + torch.arange(modulus**2) % modulus) % modulus
    key_part = key_projection(logits, modulus, keys)
    restricted = logits.mean(dim=0) + key_part
    excluded = logits - key_part

    def loss(values: torch.Tensor, index: torch.Tensor) -> float:
        return float(functional.cross_entropy(values[index], target[index]))

    def accuracy(index: torch.Tensor) -> float:
        return float((logits[index].argmax(-1) == target[index]).double().mean())

    return {
        "train_loss": loss(logits, train_index),
        "val_loss": loss(logits, val_index),
        "train_acc": accuracy(train_index),
        "val_acc": accuracy(val_index),
        "restricted_loss": loss(restricted, val_index),
        "excluded_loss": loss(excluded, train_index),
    }


def seed_verdict(curve: list[dict[str, float]]) -> dict[str, float]:
    """The two criteria of ADR-0044 on one seed's snapshots (dicts with an "epoch")."""

    def first(rows: list[dict[str, float]], key: str, test: Any) -> int | None:
        return next((i for i, row in enumerate(rows) if test(row[key])), None)

    out = {"t_mem": -1.0, "t_gen": -1.0, "t_restricted_half": -1.0, "t_val_half": -1.0,
           "excluded_over_train": 0.0, "restricted_leads": 0.0, "excluded_rises": 0.0,
           "seed_pass": 0.0}
    mem = first(curve, "train_acc", lambda v: v >= 0.99)
    gen = first(curve, "val_acc", lambda v: v >= 0.99)
    if mem is None or gen is None:
        return out
    out["t_mem"], out["t_gen"] = curve[mem]["epoch"], curve[gen]["epoch"]
    after = curve[mem + 1 :]
    for name, key in (("t_restricted_half", "restricted_loss"), ("t_val_half", "val_loss")):
        half = curve[mem][key] / 2
        i = first(after, key, lambda v: v <= half)
        if i is not None:
            out[name] = after[i]["epoch"]
    r, v = out["t_restricted_half"], out["t_val_half"]
    out["restricted_leads"] = float(r >= 0 and (v < 0 or r < v))
    before = [row for row in curve if row["epoch"] <= out["t_gen"] / 2]
    if before:
        ratio = before[-1]["excluded_loss"] / max(before[-1]["train_loss"], 1e-12)
        out["excluded_over_train"] = ratio
        out["excluded_rises"] = float(ratio >= 10)
    out["seed_pass"] = float(out["restricted_leads"] and out["excluded_rises"])
    return out


def run_seed(seed: int, epochs: int) -> tuple[list[dict[str, float]], dict[str, float], int]:
    """Train one seed on the Nanda protocol, then measure every snapshot."""
    args = exp2.build_parser().parse_args(
        ["--protocol", "nanda", "--modulus", str(MODULUS), "--full-batch"]
    )
    exp2.apply_protocol(args)
    train, val = exp2.make_modular_addition_data(MODULUS, args.train_fraction, seed)
    set_seed(seed)
    model = exp2.build_model(args)
    pairs = torch.cartesian_prod(torch.arange(MODULUS), torch.arange(MODULUS))
    index = {
        name: data.tensors[0][:, 0] * MODULUS + data.tensors[0][:, 1]
        for name, data in (("train", train), ("val", val))
    }
    snapshots: list[tuple[int, torch.Tensor]] = []

    def snapshot(epoch: int, current: Any) -> None:
        if epoch % EVERY == 0:
            with torch.no_grad():
                snapshots.append((epoch, current(pairs)[0].half()))
            logger.info(f"seed {seed} epoch {epoch}")

    exp2.train_model(
        model, *exp2.make_loaders(args, train, val), epochs=epochs, lr=args.lr,
        weight_decay=args.weight_decay, seed=seed, progress_interval=EVERY,
        on_epoch=snapshot, **exp2.optimization_kwargs(args),
    )
    energy = exp2.fourier_energy_sparsity(model.embed.weight.data.cpu(), MODULUS)
    keys = energy["top_frequencies"][: energy["k_energy_90"]]
    curve = [
        {"epoch": float(epoch),
         **progress_losses(logits.float(), MODULUS, keys, index["train"], index["val"])}
        for epoch, logits in snapshots
    ]
    metrics = {**seed_verdict(curve), "n_key_frequencies": float(len(keys)),
               "final_restricted_loss": curve[-1]["restricted_loss"],
               "final_val_loss": curve[-1]["val_loss"], "final_val_acc": curve[-1]["val_acc"]}
    return curve, metrics, count_parameters(model)


def cached_seed(seed: int, epochs: int) -> dict[str, Any]:
    """`run_seed`, stored per seed so that a finished seed is never trained twice."""
    path = CACHE / f"seed{seed}_{epochs}_p{MODULUS}_every{EVERY}.json"
    if path.exists():
        stored: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
        return stored
    start = time.monotonic()
    curve, metrics, n_parameters = run_seed(seed, epochs)
    stored = {"curve": curve, "metrics": metrics, "n_parameters": n_parameters,
              "seconds": time.monotonic() - start}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(stored), encoding="utf-8")
    return stored


def plot(curve: list[dict[str, float]], path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for key, label in (("train_loss", "train"), ("val_loss", "validation"),
                       ("restricted_loss", "restricted"), ("excluded_loss", "excluded")):
        ax.plot([r["epoch"] for r in curve], [r[key] for r in curve], label=label)
    ax.set(xlabel="epoch", ylabel="cross-entropy", yscale="log")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Restricted and excluded loss (ADR-0044)")
    parser.add_argument("--quick", action="store_true", help="300 epochs, one seed, no record")
    parser.add_argument("--seed", type=int, choices=SEEDS, help="train and cache one seed only")
    args = parser.parse_args(argv)
    quick = args.quick
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(message)s")
    epochs, seeds = (300, SEEDS[:1]) if quick else (EPOCHS, SEEDS)
    if args.seed is not None:
        cached_seed(args.seed, epochs)
        return 0
    results = [cached_seed(seed, epochs) for seed in seeds]
    rows = [r["metrics"] for r in results]
    aggregate = aggregate_metrics(rows)
    verdict = "PASS" if sum(r["seed_pass"] for r in rows) >= 2 else "FAIL"
    path = Path("results") / ("probe_grokking_progress_quick.json" if quick
                              else "grokking_progress_p113.json")
    ResultsManifest.from_run(
        experiment="grokking_progress",
        seeds=list(seeds),
        args={"adr": "0044", "modulus": MODULUS, "epochs": epochs, "every": EVERY,
              "protocol": "nanda"},
        per_seed_metrics=rows,
        aggregate=aggregate,
        wall_clock_seconds=sum(r["seconds"] for r in results),
        device=str(exp2.DEVICE),
        n_parameters=results[0]["n_parameters"],
        notes=f"ADR-0044 verdict: {verdict}",
    ).save(path)
    if not quick:  # after the record: a new file would mark the tree dirty
        plot(results[0]["curve"], Path("portfolio/figures/exp2_restricted_excluded.png"))
    logger.info(f"ADR-0044 {verdict}; wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

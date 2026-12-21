"""Capstone: does the joint model memorize modular addition or never fit it? (ADR-0047)

The measurement, the instrument gate and the verdict rule were fixed in the ADR before this code
was written.

    uv run python -m src.experiments.exp6_memorization
"""

from __future__ import annotations

import json
import logging
import time
from pathlib import Path

import matplotlib.pyplot as plt
import torch
import yaml

from src.experiments.exp6_capstone import make_modular_addition_data
from src.experiments.runner import aggregate_metrics
from src.models.decoder_only_transformer import DecoderOnlyTransformer
from src.results import ResultsManifest, count_parameters

logger = logging.getLogger(__name__)

CKPT = Path("results/remote/capstone-20k/output3/repo/checkpoints")
STEPS = tuple(range(1000, 20001, 1000))
SEEDS = (0, 1, 2)
MEMORIZES, GATE, MIN_SEEDS = 0.9, 0.01, 2
CONFIG, RECORDED = Path("configs/capstone.yaml"), Path("results/capstone_20k.json")


def accuracy(model: DecoderOnlyTransformer, x: torch.Tensor, y: torch.Tensor) -> float:
    """Accuracy of the logits at position 1; only the first two tokens are read (causal model)."""
    with torch.no_grad():
        logits = model(x[:, :2])[0][:, 1]
    return float((logits.argmax(-1) == y).float().mean())


def seed_row(curve: dict[int, tuple[float, float]], manifest_val_acc: float) -> dict[str, float]:
    """The ADR-0047 quantities of one seed from {step: (train_acc, val_acc)}."""
    train_final, val_final = curve[STEPS[-1]]
    first = next((s for s in STEPS if curve[s][0] >= MEMORIZES), -1)
    return {
        "train_acc_final": train_final, "val_acc_final": val_final,
        "manifest_val_acc": manifest_val_acc,
        "gate_ok": float(abs(val_final - manifest_val_acc) <= GATE),
        "first_step_train_90": float(first), "memorizes": float(train_final >= MEMORIZES),
        **{f"train_acc_{s}": curve[s][0] for s in STEPS},
        **{f"val_acc_{s}": curve[s][1] for s in STEPS},
    }


def verdict(rows: list[dict[str, float]]) -> str:
    if not all(r["gate_ok"] for r in rows):
        return "INVALID"
    return "PASS" if sum(r["memorizes"] for r in rows) >= MIN_SEEDS else "FAIL"


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    cfg = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    model_cfg, task = cfg["model"], cfg["task"]
    if not CKPT.is_dir():
        raise SystemExit(f"{CKPT} is missing: the capstone checkpoints are downloaded data, "
                         "not committed (see docs/agents/gpu-runs.md)")
    recorded = json.loads(RECORDED.read_text(encoding="utf-8"))
    if recorded["seeds"] != list(SEEDS):
        raise SystemExit(f"{RECORDED} has seeds {recorded['seeds']}, expected {list(SEEDS)}")
    start, rows, curves = time.monotonic(), [], {}
    for seed in SEEDS:
        train, val = make_modular_addition_data(
            task["modular"]["modulus"], task["modular"]["train_fraction"],
            task["induction"]["seq_len"], seed=seed)
        data = {"train": train.tensors, "val": val.tensors}
        curve: dict[int, tuple[float, float]] = {}
        for step in STEPS:
            model = DecoderOnlyTransformer(
                vocab_size=task["induction"]["vocab_size"] + task["modular"]["modulus"] + 10,
                d_model=model_cfg["d_model"], n_layers=model_cfg["n_layers"],
                n_heads=model_cfg["n_heads"], d_mlp=model_cfg["d_mlp"],
                dropout=model_cfg["dropout"], rotary_base=model_cfg["rotary_base"],
                rmsnorm_eps=model_cfg["rmsnorm_eps"])
            state = torch.load(CKPT / f"exp6_capstone_seed{seed}_step{step}.pt",
                               map_location="cpu", weights_only=False)
            model.load_state_dict(state["model"])
            model.eval()
            curve[step] = (accuracy(model, data["train"][0], data["train"][2]),
                           accuracy(model, data["val"][0], data["val"][2]))
        curves[seed] = curve
        rows.append(seed_row(curve, recorded["per_seed_metrics"][seed]["final_modular_acc"]))
        logger.info(f"seed {seed}: train {curve[STEPS[-1]][0]:.3f} val {curve[STEPS[-1]][1]:.3f}")
    result = verdict(rows)
    if result == "INVALID":
        logger.error("instrument gate failed: no result is reported")
        return 1
    ResultsManifest.from_run(
        experiment="capstone_memorization", seeds=list(SEEDS), args={"adr": "0047"},
        per_seed_metrics=rows, aggregate=aggregate_metrics(rows),
        wall_clock_seconds=time.monotonic() - start, device="cpu",
        n_parameters=count_parameters(model),
        notes=f"ADR-0047 verdict: {result}",
    ).save(Path("results") / "capstone_memorization.json")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for seed, curve in curves.items():
        ax.plot(STEPS, [curve[s][0] for s in STEPS], label=f"train, seed {seed}")
        ax.plot(STEPS, [curve[s][1] for s in STEPS], "--", label=f"validation, seed {seed}")
    ax.set(xlabel="step", ylabel="modular accuracy")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig("portfolio/figures/capstone_memorization.png", dpi=150)
    logger.info(f"ADR-0047 {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

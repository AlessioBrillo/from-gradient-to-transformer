"""Rung 5: does the SAE reconstruction preserve behaviour, and does it beat PCA? (ADR-0045)

The measures and the two verdict rules were fixed in the ADR before this code was written.

    uv run python -m src.experiments.exp5_fidelity
"""

from __future__ import annotations

import logging
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import torch
from torch.nn import functional
from torch.utils.data import DataLoader, TensorDataset

from src.data.loaders import batched_loader
from src.experiments.exp5_sae_dashboard import (
    DEVICE,
    SparseAutoencoder,
    analyze_features,
    harvest_activations_from_checkpoint,
    train_sae,
)
from src.experiments.induction_tasks import TaskSpec, task_datasets
from src.models.attention_only_transformer import AttentionOnlyTransformer
from src.models.pca import PCA
from src.reproducibility import set_seed
from src.results import ResultsManifest, count_parameters

logger = logging.getLogger(__name__)

MODEL_SEEDS = (0, 1, 2)
SAE_SEED = 42
CKPT = "results/remote/induction-standard-v2/output/repo/checkpoints/induction_standard"
ARCH = {"vocab_size": 2048, "d_model": 64, "n_layers": 2, "n_heads": 4, "max_seq_len": 64}
MIN_RECOVERED, MIN_PCA_WINS = 0.95, 2
Replace = Callable[[torch.Tensor], torch.Tensor]


def loss_recovered(ce_clean: float, ce_zero: float, ce: float) -> float:
    """(CE_zero - CE) / (CE_zero - CE_clean): 1 is the clean model, 0 is a zeroed stream."""
    return (ce_zero - ce) / (ce_zero - ce_clean)


def verdicts(rows: list[dict[str, float]]) -> tuple[bool, bool]:
    """The two ADR-0045 verdicts: fidelity on every model, and a win over PCA on most."""
    fidelity = all(r["sae_loss_recovered"] >= MIN_RECOVERED for r in rows)
    wins = sum(r["sae_loss_recovered"] > r["pca_loss_recovered"] for r in rows)
    return fidelity, wins >= MIN_PCA_WINS


@torch.no_grad()
def ce_with(model: AttentionOnlyTransformer, data: TensorDataset, replace: Replace | None) -> float:
    """Next-token cross-entropy on the predictable half, with `ln_final`'s input replaced."""
    handle = None
    if replace is not None:
        handle = model.ln_final.register_forward_pre_hook(lambda _m, inp: (replace(inp[0]),))
    total, count = 0.0, 0
    for x, y in DataLoader(data, batch_size=64):
        logits, _ = model(x.to(DEVICE))
        half = x.shape[1] // 2
        total += float(functional.cross_entropy(
            logits[:, half:].reshape(-1, logits.shape[-1]), y[:, half:].reshape(-1).to(DEVICE),
            reduction="sum"))
        count += y[:, half:].numel()
    if handle is not None:
        handle.remove()
    return total / count


def train_dictionary(
    model_seed: int, epochs: int, num_samples: int
) -> tuple[SparseAutoencoder, torch.Tensor, dict[str, Any]]:
    """The ADR-0043 dictionary of one source model: (SAE, its activations, their analysis).

    Seeded before anything is drawn, in the order of `exp5_sae_dashboard.run_single_seed`. Until
    2026-12-23 the weights came from the ambient stream, so "SAE seed 42" was not true here
    (Honesty Ledger).
    """
    set_seed(SAE_SEED)
    activations = harvest_activations_from_checkpoint(
        Path(CKPT) / f"exp1_checkpoint_seed{model_seed}.pt",
        ARCH["vocab_size"], ARCH["max_seq_len"], ARCH["d_model"], ARCH["n_layers"],
        ARCH["n_heads"], num_samples, SAE_SEED, task="periodic", source_model_seed=model_seed,
        source_git_sha="191cde3", source_epochs=3000)
    dataset = TensorDataset(activations, torch.zeros(len(activations), 1))
    sae = SparseAutoencoder(d_model=ARCH["d_model"], n_features=64)
    train_sae(sae, batched_loader(dataset, 256), epochs=epochs, lr=1e-3,
              l1_coeff=1e-3, seed=SAE_SEED, resample_dead_every=200)
    sae.eval()
    return sae, activations, analyze_features(sae, dataset)


def run_model(model_seed: int, epochs: int, num_samples: int) -> dict[str, float]:
    ckpt = Path(CKPT) / f"exp1_checkpoint_seed{model_seed}.pt"
    sae, activations, analysis = train_dictionary(model_seed, epochs, num_samples)
    k = max(1, round(analysis["l0_sparsity"]))
    pca = PCA(n_components=k).fit(activations.numpy())

    def via_sae(h: torch.Tensor) -> torch.Tensor:
        recon: torch.Tensor = sae(h.reshape(-1, h.shape[-1]))[0]
        return recon.reshape(h.shape)

    def via_pca(h: torch.Tensor) -> torch.Tensor:
        flat = h.reshape(-1, h.shape[-1]).cpu().numpy()
        back = pca.inverse_transform(pca.transform(flat))
        return torch.from_numpy(np.asarray(back)).float().to(h.device).reshape(h.shape)

    model = AttentionOnlyTransformer(**ARCH)
    raw = torch.load(ckpt, map_location=DEVICE)
    model.load_state_dict(raw["model"] if "model" in raw else raw)
    model.to(DEVICE).eval()
    spec = TaskSpec.periodic(vocab_size=ARCH["vocab_size"], seq_len=ARCH["max_seq_len"])
    data, _ = task_datasets(spec, 2000, 1, 1000 + model_seed)
    clean = ce_with(model, data, None)
    zero = ce_with(model, data, torch.zeros_like)
    ce_sae, ce_pca = ce_with(model, data, via_sae), ce_with(model, data, via_pca)
    return {
        "ce_clean": clean, "ce_zero": zero, "ce_sae": ce_sae, "ce_pca": ce_pca,
        "sae_loss_recovered": loss_recovered(clean, zero, ce_sae),
        "pca_loss_recovered": loss_recovered(clean, zero, ce_pca),
        "pca_components": float(k), "dead_rate": float(analysis["dead_rate"]),
        "n_parameters": float(count_parameters(sae)),
    }


def main(quick: bool = False) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(message)s")
    if not Path(CKPT).is_dir():
        raise SystemExit(f"{CKPT} is missing: the source-model checkpoints are downloaded "
                         "data, not committed (see docs/agents/gpu-runs.md)")
    epochs, num_samples = (5, 2000) if quick else (1000, 50000)
    start, rows = time.monotonic(), []
    for seed in MODEL_SEEDS[: 1 if quick else 3]:
        rows.append(run_model(seed, epochs, num_samples))
        logger.info(f"model {seed}: {rows[-1]}")
    from src.experiments.runner import aggregate_metrics

    fidelity, beats = verdicts(rows)
    ResultsManifest.from_run(
        experiment="sae_fidelity", seeds=list(MODEL_SEEDS[: len(rows)]),
        args={"adr": "0045", "n_features": 64, "resample_dead_every": 200, "epochs": epochs},
        per_seed_metrics=rows, aggregate=aggregate_metrics(rows),
        wall_clock_seconds=time.monotonic() - start, device=str(DEVICE),
        n_parameters=int(rows[0]["n_parameters"]),
        notes=f"ADR-0045 fidelity {'PASS' if fidelity else 'FAIL'}; "
              f"against PCA {'PASS' if beats else 'FAIL'}",
    ).save(Path("results") / ("probe_sae_fidelity_quick.json" if quick else "sae_fidelity.json"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(quick="--quick" in __import__("sys").argv))

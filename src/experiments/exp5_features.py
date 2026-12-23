"""Rung 5: what do the live SAE features encode, and are they more nameable than PCA? (ADR-0049)

The measure, the 0.5 threshold and the two verdict rules were fixed in the ADR before this code
was written.

    uv run python -m src.experiments.exp5_features
"""

from __future__ import annotations

import logging
import time
from pathlib import Path

import numpy as np
import torch
from torch.utils.data import DataLoader, TensorDataset

from src.data.loaders import batched_loader
from src.experiments.exp5_fidelity import ARCH, CKPT, MODEL_SEEDS
from src.experiments.exp5_sae_dashboard import (
    DEVICE,
    SparseAutoencoder,
    harvest_activations_from_checkpoint,
    train_sae,
)
from src.experiments.induction_tasks import TaskSpec, task_datasets
from src.models.attention_only_transformer import AttentionOnlyTransformer
from src.models.pca import PCA
from src.results import ResultsManifest, count_parameters

logger = logging.getLogger(__name__)

# --- Frozen by ADR-0049 ------------------------------------------------------------------
MIN_EXPLAINED, MIN_SHARE, MIN_PCA_WINS = 0.5, 0.5, 2


def adjusted_eta2(a: np.ndarray, labels: np.ndarray) -> float:
    """Adjusted eta-squared of one column `a` against integer `labels`; 0 for a flat column."""
    n = len(a)
    total = float(((a - a.mean()) ** 2).sum())
    if total <= 0.0:
        return 0.0
    _, inv = np.unique(labels, return_inverse=True)
    k = int(inv.max()) + 1
    counts = np.bincount(inv, minlength=k)
    means = np.bincount(inv, weights=a, minlength=k) / counts
    between = float((counts * (means - a.mean()) ** 2).sum())
    eta2 = between / total
    if n <= k:
        return 0.0
    return float(1 - (1 - eta2) * (n - 1) / (n - k))


def explained_fraction(
    cols: np.ndarray, tokens: np.ndarray, positions: np.ndarray
) -> tuple[int, int]:
    """(explained, live) over the columns of `cols`: a column is explained when the larger of its
    adjusted eta-squared against the token and the position is at least MIN_EXPLAINED."""
    live = explained = 0
    for j in range(cols.shape[1]):
        a = cols[:, j]
        if not (np.abs(a) > 1e-6).any() or a.std() == 0.0:
            continue
        live += 1
        if max(adjusted_eta2(a, tokens), adjusted_eta2(a, positions)) >= MIN_EXPLAINED:
            explained += 1
    return explained, live


def verdicts(rows: list[dict[str, float]]) -> tuple[bool, bool]:
    """The two ADR-0049 verdicts: most live features nameable on every model, and more than PCA."""
    nameable = all(r["s_sae"] >= MIN_SHARE for r in rows)
    wins = sum(r["s_sae"] > r["s_pca"] for r in rows)
    return nameable, wins >= MIN_PCA_WINS


@torch.no_grad()
def held_out(
    model: AttentionOnlyTransformer, seed: int
) -> tuple[torch.Tensor, np.ndarray, np.ndarray]:
    """Input of `ln_final` at every position of 2000 held-out sequences, with token and position."""
    spec = TaskSpec.periodic(vocab_size=ARCH["vocab_size"], seq_len=ARCH["max_seq_len"])
    data, _ = task_datasets(spec, 2000, 1, 1000 + seed)
    seen: list[torch.Tensor] = []
    handle = model.ln_final.register_forward_pre_hook(lambda _m, inp: seen.append(inp[0].cpu()))
    xs = []
    for x, _ in DataLoader(data, batch_size=64):
        model(x.to(DEVICE))
        xs.append(x)
    handle.remove()
    tokens = torch.cat(xs)
    acts = torch.cat(seen).reshape(-1, ARCH["d_model"])
    positions = np.tile(np.arange(tokens.shape[1]), tokens.shape[0])
    return acts, tokens.reshape(-1).numpy(), positions


def run_model(model_seed: int, epochs: int, num_samples: int) -> dict[str, float]:
    ckpt = Path(CKPT) / f"exp1_checkpoint_seed{model_seed}.pt"
    train_acts = harvest_activations_from_checkpoint(
        ckpt, ARCH["vocab_size"], ARCH["max_seq_len"], ARCH["d_model"], ARCH["n_layers"],
        ARCH["n_heads"], num_samples, 42, task="periodic", source_model_seed=model_seed,
        source_git_sha="191cde3", source_epochs=3000)
    dataset = TensorDataset(train_acts, torch.zeros(len(train_acts), 1))
    sae = SparseAutoencoder(d_model=ARCH["d_model"], n_features=64)
    train_sae(sae, batched_loader(dataset, 256), epochs=epochs, lr=1e-3,
              l1_coeff=1e-3, seed=42, resample_dead_every=200)
    sae.eval()
    pca = PCA(n_components=64).fit(train_acts.numpy())
    model = AttentionOnlyTransformer(**ARCH)
    raw = torch.load(ckpt, map_location=DEVICE)
    model.load_state_dict(raw["model"] if "model" in raw else raw)
    model.to(DEVICE).eval()
    acts, tokens, positions = held_out(model, model_seed)
    with torch.no_grad():
        feats = sae.get_feature_activations(acts.to(DEVICE)).cpu().numpy()
    scores = np.asarray(pca.transform(acts.numpy()))
    e_sae, l_sae = explained_fraction(feats, tokens, positions)
    e_pca, l_pca = explained_fraction(scores, tokens, positions)
    return {
        "live_sae": float(l_sae), "explained_sae": float(e_sae), "s_sae": e_sae / max(l_sae, 1),
        "live_pca": float(l_pca), "explained_pca": float(e_pca), "s_pca": e_pca / max(l_pca, 1),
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

    nameable, beats = verdicts(rows)
    ResultsManifest.from_run(
        experiment="sae_features", seeds=list(MODEL_SEEDS[: len(rows)]),
        args={"adr": "0049", "n_features": 64, "resample_dead_every": 200, "epochs": epochs},
        per_seed_metrics=rows, aggregate=aggregate_metrics(rows),
        wall_clock_seconds=time.monotonic() - start, device=str(DEVICE),
        n_parameters=int(rows[0]["n_parameters"]),
        notes=f"ADR-0049 nameable {'PASS' if nameable else 'FAIL'}; "
              f"more than PCA {'PASS' if beats else 'FAIL'}",
    ).save(Path("results") / ("probe_sae_features_quick.json" if quick else "sae_features.json"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

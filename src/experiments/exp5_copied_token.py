"""Rung 5: do the dictionary features follow the token about to be copied? (ADR-0055)

The labels, the threshold and the verdict were fixed in the ADR before this code was written.

    uv run python -m src.experiments.exp5_copied_token
"""

from __future__ import annotations

import logging
import time
from pathlib import Path

import numpy as np
import torch

from src.experiments.exp5_features import adjusted_eta2, held_out
from src.experiments.exp5_fidelity import ARCH, CKPT, MODEL_SEEDS, train_dictionary
from src.experiments.exp5_sae_dashboard import DEVICE
from src.experiments.runner import aggregate_metrics
from src.models.attention_only_transformer import AttentionOnlyTransformer
from src.models.pca import PCA
from src.results import ResultsManifest, count_parameters

logger = logging.getLogger(__name__)

# --- Frozen by ADR-0055 ------------------------------------------------------------------
MIN_EXPLAINED, MIN_SHARE = 0.5, 0.5
Labels = dict[str, np.ndarray]


def predictable(tokens: np.ndarray, positions: np.ndarray) -> tuple[np.ndarray, Labels]:
    """(rows where the next token is a copy, their labels), from flat rows of whole sequences.

    A sequence repeats its first half, and the model reads all of it but the last token: the token
    to copy at position p is the one at p + 1 - period.
    """
    length = int(positions.max()) + 1
    period = (length + 1) // 2
    rows = np.flatnonzero(positions >= period)
    return rows, {"copied": tokens[rows + 1 - period], "token": tokens[rows],
                  "position": positions[rows]}


def shares(columns: np.ndarray, labels: Labels) -> dict[str, float]:
    """The share of live columns that follow each label, and how many are live."""
    live = [j for j in range(columns.shape[1])
            if (np.abs(columns[:, j]) > 1e-6).any() and columns[:, j].std() > 0.0]
    follow = {name: sum(adjusted_eta2(columns[:, j], label) >= MIN_EXPLAINED for j in live)
              for name, label in labels.items()}
    return {"live": float(len(live)), **{k: v / max(len(live), 1) for k, v in follow.items()}}


def tokens_for_half(columns: np.ndarray, label: np.ndarray) -> float:
    """Median over live features of how many tokens hold half of the feature's activation."""
    counts = []
    for j in range(columns.shape[1]):
        per_token = np.sort(np.bincount(label, weights=np.abs(columns[:, j])))[::-1]
        if per_token.sum() > 0:
            counts.append(int(np.searchsorted(per_token.cumsum(), per_token.sum() / 2)) + 1)
    return float(np.median(counts))


def run_model(model_seed: int, epochs: int = 1000, num_samples: int = 50000) -> dict[str, float]:
    sae, train_acts, _ = train_dictionary(model_seed, epochs, num_samples)
    model = AttentionOnlyTransformer(**ARCH)
    raw = torch.load(Path(CKPT) / f"exp1_checkpoint_seed{model_seed}.pt", map_location=DEVICE)
    model.load_state_dict(raw["model"] if "model" in raw else raw)
    acts, tokens, positions = held_out(model.to(DEVICE).eval(), model_seed)
    rows, labels = predictable(tokens, positions)
    with torch.no_grad():
        features = sae.get_feature_activations(acts[rows].to(DEVICE)).cpu().numpy()
    pca = PCA(n_components=64).fit(train_acts.numpy())
    components = np.asarray(pca.transform(acts[rows].numpy()))
    return {
        **{f"sae_{k}": v for k, v in shares(features, labels).items()},
        **{f"pca_{k}": v for k, v in shares(components, labels).items()},
        "tokens_for_half": tokens_for_half(features, labels["copied"]),
        "n_parameters": float(count_parameters(sae)),
    }


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(message)s")
    if not Path(CKPT).is_dir():
        raise SystemExit(f"{CKPT} is missing: downloaded data, see docs/agents/gpu-runs.md")
    start, rows = time.monotonic(), []
    for seed in MODEL_SEEDS:
        rows.append(run_model(seed))
        logger.info(f"model {seed}: {rows[-1]}")
    passed = all(r["sae_copied"] >= MIN_SHARE for r in rows)
    for row in rows:
        row["adr0055_pass"] = float(passed)
    ResultsManifest.from_run(
        experiment="sae_copied_token", seeds=list(MODEL_SEEDS),
        args={"adr": "0055", "n_features": 64, "resample_dead_every": 200, "epochs": 1000},
        per_seed_metrics=rows, aggregate=aggregate_metrics(rows),
        wall_clock_seconds=time.monotonic() - start, device=str(DEVICE),
        n_parameters=int(rows[0]["n_parameters"]),
        notes=f"ADR-0055 {'PASS' if passed else 'FAIL'}",
    ).save(Path("results/sae_copied_token.json"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

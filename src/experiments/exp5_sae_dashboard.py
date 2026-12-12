#!/usr/bin/env python3
"""Rung 5 — Sparse autoencoder feature dashboard.

Trains an SAE on activations from a small transformer's residual stream.
Evaluates feature interpretability via sparsity/reconstruction tradeoff and
dead feature analysis.

Usage:
    python -m src.experiments.exp5_sae_dashboard --seed 42
    # real activations instead of synthetic:
    python -m src.experiments.exp5_sae_dashboard --activations-from <ckpt.pt> \
        --source-d-model 32 --seeds 0,1,2

Output:
    - figures/exp5_sparsity_tradeoff.png
    - figures/exp5_feature_histogram.png
    - results/exp5_sae_dashboard.json (manifest)
    - Console: SAE metrics (L0, FVE, dead/never-fires rates)

The docstring used to promise an "interactive feature dashboard via sae-vis"
and advise SAELens; both were dropped as dead dependencies on 2026-08-01
(see pyproject.toml) and neither was ever implemented here. What this module
produces is the analysis plus the figures above.
"""

import argparse
import logging
from pathlib import Path
from typing import Any, Optional, cast

import matplotlib.pyplot as plt
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset
from tqdm import tqdm

from src.experiments.checkpointing import validate_checkpoint_provenance
from src.experiments.runner import aggregate_metrics, parse_seeds, run_seeds
from src.reproducibility import set_seed
from src.results import (
    ResultsManifest,
    count_parameters,
    per_seed_manifest_path,
    resolve_manifest_path,
)

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
FIGURES_DIR = Path("figures")

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")


# ---------------------------------------------------------------------------
# Toy activation generator (simulates transformer residual stream)
# ---------------------------------------------------------------------------
class ActivationGenerator:
    """Generates synthetic residual stream activations with known feature structure.

    Simulates the output of a transformer's residual stream by mixing a sparse
    set of ground-truth features with noise. The SAE should recover these
    features.
    """

    def __init__(
        self,
        d_model: int,
        n_true_features: int,
        sparsity: float = 0.05,
        seed: int = 42,
    ) -> None:
        rng = np.random.default_rng(seed)
        self.d_model = d_model
        self.n_true_features = n_true_features

        # Generate ground-truth feature directions (approximately orthogonal)
        W = rng.standard_normal((n_true_features, d_model))
        self.feature_directions = torch.tensor(
            W / (np.linalg.norm(W, axis=1, keepdims=True) + 1e-8),
            dtype=torch.float32,
        )

        # Feature activation distribution
        self.sparsity = sparsity
        self.rng = rng

    def generate(self, n_samples: int) -> tuple[torch.Tensor, torch.Tensor]:
        """Generate n_samples of residual stream activations.

        Returns:
            Tuple of (activations, features), each of shape
            (n_samples, d_model) and (n_samples, n_true_features)
            respectively. Annotated `-> torch.Tensor` before 2026-08-02,
            which was wrong -- this always returned a 2-tuple.
        """
        # Sparse feature activations
        mask = self.rng.binomial(1, self.sparsity, size=(n_samples, self.n_true_features))
        magnitudes = self.rng.exponential(scale=1.0, size=(n_samples, self.n_true_features))
        features = torch.tensor(mask * magnitudes, dtype=torch.float32)

        # Mix features into activations
        activations = features @ self.feature_directions

        # Add small noise
        noise = torch.randn_like(activations) * 0.1
        return activations + noise, features


# ---------------------------------------------------------------------------
# Sparse Autoencoder
# ---------------------------------------------------------------------------
class SparseAutoencoder(nn.Module):
    """Bricken et al. ("Towards Monosemanticity") ReLU sparse autoencoder:

        f     = ReLU(W_enc (x - b_dec) + b_enc)
        x_hat = W_dec f + b_dec

    The pre-encoder bias subtraction (`x - b_dec`) matters: it centers the
    input around the decoder's own bias before encoding, letting `b_dec`
    absorb a shared constant offset in the activations directly, rather
    than forcing every latent direction to spend sparsity budget
    reconstructing it. Before 2026-08-02, this SAE had no `b_dec` at all —
    the decoder was strictly bias-free (`nn.Linear(n_features, d_model,
    bias=False)`) — so any constant offset in the input had to be
    reconstructed entirely through the ReLU latent.
    """

    def __init__(
        self,
        d_model: int,
        n_features: int,
    ) -> None:
        super().__init__()
        self.d_model = d_model
        self.n_features = n_features

        self.encoder = nn.Linear(d_model, n_features, bias=True)
        self.decoder = nn.Linear(n_features, d_model, bias=False)
        self.b_dec = nn.Parameter(torch.zeros(d_model))

        # Initialize decoder weights to unit norm (SAE convention)
        self._init_weights()

    def _init_weights(self) -> None:
        nn.init.kaiming_uniform_(self.encoder.weight, a=np.sqrt(5))
        nn.init.zeros_(self.encoder.bias)
        nn.init.kaiming_uniform_(self.decoder.weight, a=np.sqrt(5))
        self._normalize_decoder()

    def _normalize_decoder(self) -> None:
        """Normalize decoder weight columns to unit norm."""
        with torch.no_grad():
            self.decoder.weight.data = nn.functional.normalize(self.decoder.weight.data, dim=0)

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        """Forward pass.

        Args:
            x: (batch, d_model) activations.

        Returns:
            Tuple of (reconstruction, latent_features).
        """
        latent = torch.relu(self.encoder(x - self.b_dec))
        recon = self.decoder(latent) + self.b_dec
        return recon, latent

    @torch.no_grad()
    def get_feature_activations(self, x: torch.Tensor) -> torch.Tensor:
        """Get sparse feature activations without reconstruction."""
        return torch.relu(self.encoder(x - self.b_dec))


# ---------------------------------------------------------------------------
# Training
# ---------------------------------------------------------------------------
# ADR-0043 (after Bricken et al. 2023): same "dead" threshold as `analyze_features`.
DEAD_THRESHOLD = 1e-4
RESAMPLE_SAMPLES = 8192
RESAMPLE_ENCODER_SCALE = 0.2


@torch.no_grad()
def resample_dead_features(
    model: SparseAutoencoder,
    optimizer: torch.optim.Optimizer,
    data: torch.Tensor,
    frequency: torch.Tensor,
) -> int:
    """Re-initialise the features that fired on fewer than `DEAD_THRESHOLD` of inputs.

    Each dead feature takes one input, drawn with probability proportional to its squared
    reconstruction error. Returns how many features were resampled.
    """
    dead = (frequency < DEAD_THRESHOLD).nonzero().flatten()
    if len(dead) == 0:
        return 0
    pool = data[torch.randperm(len(data))[:RESAMPLE_SAMPLES]].to(model.b_dec.device)
    weights = (model(pool)[0] - pool).pow(2).mean(dim=-1).pow(2)
    picks = pool[torch.multinomial(weights, len(dead), replacement=False)]
    directions = nn.functional.normalize(picks - model.b_dec, dim=-1)

    alive = torch.ones(model.n_features, dtype=torch.bool)
    alive[dead] = False
    norms = model.encoder.weight[alive].norm(dim=-1)
    scale = RESAMPLE_ENCODER_SCALE * (norms.mean() if len(norms) else torch.tensor(1.0))

    model.decoder.weight[:, dead] = directions.T
    model.encoder.weight[dead] = directions * scale
    model.encoder.bias[dead] = 0.0
    for param, index in (
        (model.encoder.weight, (dead,)),
        (model.encoder.bias, (dead,)),
        (model.decoder.weight, (slice(None), dead)),
    ):
        state = optimizer.state.get(param, {})
        for moment in ("exp_avg", "exp_avg_sq"):
            if moment in state:
                state[moment][index] = 0.0
    return len(dead)


def train_sae(
    model: SparseAutoencoder,
    loader: DataLoader[Any],
    epochs: int,
    lr: float,
    l1_coeff: float,
    seed: int,
    resample_dead_every: int = 0,
) -> dict[str, Any]:
    """Train the SAE with reconstruction + L1 sparsity loss.

    Loss = MSE(reconstruction, input) + l1_coeff * L1(latent)
    """
    set_seed(seed)
    model = model.to(DEVICE)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    mse_loss = nn.MSELoss()

    history: dict[str, list[float]] = {"loss": [], "mse": [], "l1": [], "l0": []}

    for epoch in tqdm(range(epochs), desc="Training SAE"):
        epoch_loss = 0.0
        epoch_mse = 0.0
        epoch_l1 = 0.0
        epoch_l0 = 0.0
        n_batches = 0
        fired = torch.zeros(model.n_features, device=DEVICE)
        n_inputs = 0

        for x, _ in loader:
            x = x.to(DEVICE)
            recon, latent = model(x)
            l2 = mse_loss(recon, x)
            l1 = latent.abs().sum(dim=-1).mean()
            loss = l2 + l1_coeff * l1

            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

            # Normalize decoder columns after each step
            model._normalize_decoder()

            epoch_loss += loss.item()
            epoch_mse += l2.item()
            epoch_l1 += l1.item()
            epoch_l0 += (latent > 1e-6).float().sum(dim=-1).mean().item()
            n_batches += 1
            if resample_dead_every:
                fired += (latent.detach() > 1e-6).float().sum(dim=0)
                n_inputs += len(x)

        # Never after the last epoch: a resampled feature needs training before it is measured.
        if resample_dead_every and (epoch + 1) % resample_dead_every == 0 and epoch + 1 < epochs:
            data = cast(TensorDataset, loader.dataset).tensors[0]
            n = resample_dead_features(model, optimizer, data, fired / n_inputs)
            logger.info(f"Epoch {epoch + 1}: resampled {n} dead features")

        history["loss"].append(epoch_loss / n_batches)
        history["mse"].append(epoch_mse / n_batches)
        history["l1"].append(epoch_l1 / n_batches)
        history["l0"].append(epoch_l0 / n_batches)

        if (epoch + 1) % 100 == 0:
            logger.info(
                f"Epoch {epoch + 1:4d} | loss: {history['loss'][-1]:.4f} | "
                f"MSE: {history['mse'][-1]:.4f} | L1: {history['l1'][-1]:.4f} | "
                f"L0: {history['l0'][-1]:.2f}"
            )

    return history


# ---------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------
def analyze_features(
    model: SparseAutoencoder,
    dataset: TensorDataset,
    feature_activations: torch.Tensor | None = None,
) -> dict[str, Any]:
    """Analyze SAE feature quality.

    Metrics:
    - Dead features: features that fire on fewer than `dead_threshold` of
      inputs, evaluated against a fixed, dictionary-size-independent
      threshold (see below) — not one that scales with n_features.
    - Feature sparsity (L0): average number of active features per input
    - Loss recovered: fraction of MSE explained by SAE
    """
    model.eval()

    if feature_activations is None:
        loader = DataLoader(dataset, batch_size=256, shuffle=False)
        all_latent = []
        with torch.no_grad():
            for x, _ in loader:
                x = x.to(DEVICE)
                latent = model.get_feature_activations(x)
                all_latent.append(latent.cpu())
        feature_activations = torch.cat(all_latent, dim=0)

    n_samples = feature_activations.size(0)

    # Feature frequency: how often each feature is active
    active_counts = (feature_activations > 1e-6).float().sum(dim=0)
    feature_freq = active_counts / n_samples

    # Dead features: a fixed absolute firing-frequency threshold (1e-4, i.e.
    # "fires on <0.01% of inputs"), independent of dictionary size. The
    # previous threshold — 1/(10*n_features) — got *looser* as the
    # dictionary grew (at n_features=512 it accepted anything firing on
    # >=0.02% of inputs as "alive"), which is backwards: a bigger dictionary
    # should make it *harder*, not easier, to call a feature alive.  1e-4 is
    # a defensible, size-independent convention consistent with SAE dead-
    # feature reporting practice (Bricken et al. 2023; Cunningham et al.
    # 2024). We also report `never_fires` — the strictest and least
    # ambiguous reading of "dead" (zero activations in the evaluation set).
    dead_threshold = 1e-4
    dead_features = (feature_freq < dead_threshold).sum().item()
    never_fires = (feature_freq == 0).sum().item()
    total_features = model.n_features
    dead_rate = dead_features / total_features
    never_fires_rate = never_fires / total_features

    # L0 sparsity
    l0 = (feature_activations > 1e-6).float().sum(dim=-1).mean().item()

    # Feature magnitude distribution
    mean_activation = feature_activations.mean(dim=0)
    max_activation = feature_activations.max(dim=0).values
    median_activation = feature_activations.median(dim=0).values

    return {
        "dead_features": dead_features,
        "dead_threshold": dead_threshold,
        "never_fires": never_fires,
        "never_fires_rate": never_fires_rate,
        "total_features": total_features,
        "dead_rate": dead_rate,
        "l0_sparsity": l0,
        "feature_frequency": feature_freq.numpy(),
        "mean_activation": mean_activation.numpy(),
        "max_activation": max_activation.numpy(),
        "median_activation": median_activation.numpy(),
    }


def evaluate_reconstruction(
    model: SparseAutoencoder,
    loader: DataLoader[Any],
) -> dict[str, Any]:
    """Evaluate reconstruction quality.

    Metrics:
    - MSE: mean squared error between original and reconstructed
    - Fraction of variance explained (FVE)
    """
    model.eval()
    total_mse = 0.0
    total_var = 0.0
    n_samples = 0

    with torch.no_grad():
        for x, _ in loader:
            x = x.to(DEVICE)
            recon, _ = model(x)
            total_mse += ((x - recon) ** 2).sum().item()
            total_var += ((x - x.mean(dim=0, keepdim=True)) ** 2).sum().item()
            n_samples += x.size(0)

    mse = total_mse / (n_samples * model.d_model)
    fve = 1.0 - total_mse / (total_var + 1e-8)

    return {"mse": mse, "fve": float(fve)}


# ---------------------------------------------------------------------------
# Plotting
# ---------------------------------------------------------------------------
def plot_sparsity_tradeoff(
    feature_freq: np.ndarray,
    save_path: Path,
) -> None:
    """Plot feature frequency distribution.

    Good SAEs have a "heavy tail" distribution: a few features are very active,
    most are rarely active.
    """
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Histogram of feature frequencies
    ax = axes[0]
    ax.hist(feature_freq, bins=50, alpha=0.7, color="steelblue", edgecolor="white")
    ax.set_xlabel("Feature Activation Frequency")
    ax.set_ylabel("Number of Features")
    ax.set_title("Feature Frequency Distribution", fontsize=14)
    ax.set_yscale("log")
    ax.grid(True, alpha=0.3)

    # Sorted feature frequencies (rank-frequency plot)
    ax = axes[1]
    sorted_freq = np.sort(feature_freq)[::-1]
    ax.plot(sorted_freq, linewidth=1.5, color="steelblue")
    ax.set_xlabel("Feature Rank")
    ax.set_ylabel("Activation Frequency")
    ax.set_title("Feature Rank-Frequency (Zipf plot)", fontsize=14)
    ax.set_yscale("log")
    ax.grid(True, alpha=0.3)

    fig.tight_layout()
    fig.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info(f"Saved sparsity tradeoff to {save_path}")


def plot_feature_histogram(
    feature_analysis: dict[str, Any],
    save_path: Path,
) -> None:
    """Plot mean and max activation per feature."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Mean activation
    ax = axes[0]
    ax.hist(
        feature_analysis["mean_activation"],
        bins=50,
        alpha=0.7,
        color="crimson",
        edgecolor="white",
    )
    ax.set_xlabel("Mean Feature Activation")
    ax.set_ylabel("Number of Features")
    ax.set_title("Mean Activation Distribution", fontsize=14)
    ax.set_yscale("log")
    ax.grid(True, alpha=0.3)

    # Max activation
    ax = axes[1]
    ax.hist(
        feature_analysis["max_activation"],
        bins=50,
        alpha=0.7,
        color="darkgreen",
        edgecolor="white",
    )
    ax.set_xlabel("Max Feature Activation")
    ax.set_ylabel("Number of Features")
    ax.set_title("Max Activation Distribution", fontsize=14)
    ax.set_yscale("log")
    ax.grid(True, alpha=0.3)

    fig.tight_layout()
    fig.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info(f"Saved feature histogram to {save_path}")


# ---------------------------------------------------------------------------
# Real activation harvesting (Micro-Phase 8, the Evidence Pass)
# ---------------------------------------------------------------------------
def harvest_activations_from_checkpoint(
    checkpoint_path: Path,
    vocab_size: int,
    seq_len: int,
    d_model: int,
    n_layers: int,
    n_heads: int,
    num_samples: int,
    seed: int,
    task: str = "periodic",
    source_model_seed: Optional[int] = None,
    source_git_sha: Optional[str] = None,
    source_epochs: Optional[int] = None,
) -> torch.Tensor:
    """Harvest real residual-stream activations from a trained
    induction-heads checkpoint (either the `--save-model` plain state_dict or
    the per-seed rolling resume checkpoint `--seeds` runs leave on disk),
    instead of `ActivationGenerator`'s synthetic baseline.

    Hooks the input to `ln_final` — the final residual stream, exactly what
    an SAE trained on "the model's residual stream" is supposed to mean —
    across a batch of real induction-task sequences, then flattens the
    (batch, position, d_model) activations into (n_samples, d_model). The
    `vocab_size`/`seq_len`/`d_model`/`n_layers`/`n_heads` arguments must
    match the architecture the checkpoint was actually trained with; a
    state-dict-only checkpoint carries no architecture metadata of its own.

    ``source_model_seed`` is the seed of the *model* the checkpoint came
    from. The SAE seed is a different number (it varies the dictionary, not
    the activations), so a run that points at
    ``exp1_checkpoint_seed0.pt`` must say ``source_model_seed=0``; a mismatch
    is refused rather than silently training the SAE on another model.

    ``source_git_sha`` and ``source_epochs`` enforce that the checkpoint is
    the final model exp1 reported at the pre-registered commit; a checkpoint
    from another commit, a dirty tree, or a stale epoch is refused. This is
    the same provenance contract exp4 enforces, so Rungs 4 and 5 always
    analyse the same instrumented model.

    Returns:
        Tensor of shape (num_samples, d_model) — no ground-truth "true
        features" exist for real activations, unlike ActivationGenerator's
        synthetic output.
    """
    from src.experiments.induction_tasks import (
        TASK_VARIABLE,
        TaskSpec,
        task_datasets,
    )
    from src.models.attention_only_transformer import AttentionOnlyTransformer

    model = AttentionOnlyTransformer(
        vocab_size=vocab_size,
        d_model=d_model,
        n_layers=n_layers,
        n_heads=n_heads,
        max_seq_len=seq_len,
    )
    raw = torch.load(checkpoint_path, map_location=DEVICE)
    # Two checkpoint formats reach this function. `--save-model` writes a plain
    # state_dict (figures/exp1_trained_model.pt, single-seed runs only), while
    # the `--seeds` runs leave the *rolling resume* checkpoint at
    # checkpoints/<prefix>_checkpoint_seed<N>.pt — a dict carrying
    # model/optimizer/scheduler/rng_state/history. run_single_seed never calls
    # --save-model, so without unwrapping here the Rung 1 -> Rung 5 cascade
    # ("SAE on activations from a confirmed-head checkpoint") could only run
    # on single-seed models. Accept both; the "model" key is the state_dict.
    state_dict = raw
    if isinstance(raw, dict) and "model" in raw:
        validate_checkpoint_provenance(
            raw,
            checkpoint_path,
            expected_seed=source_model_seed,
            expected_task=task,
            expected_git_sha=source_git_sha,
            expected_epochs=source_epochs,
            expected_arch={
                "vocab_size": vocab_size,
                "d_model": d_model,
                "n_layers": n_layers,
                "n_heads": n_heads,
                "max_seq_len": seq_len,
            },
            source_label="--activations-from",
        )
        state_dict = raw["model"]
    model.load_state_dict(state_dict)
    model.to(DEVICE)
    model.eval()

    captured: list[torch.Tensor] = []

    def _hook(module: nn.Module, inp: tuple[Any, ...], out: torch.Tensor) -> None:
        captured.append(inp[0].detach().cpu())

    handle = model.ln_final.register_forward_hook(_hook)

    positions_per_seq = seq_len - 1
    num_sequences = max(32, (num_samples // positions_per_seq) + 1)
    # The activations must come from the *same task* the checkpoint was
    # trained on: a model trained on the variable-distance task has never
    # seen a periodic sequence, and harvesting the wrong distribution would
    # measure a dictionary on activations the model cannot produce.
    if task == TASK_VARIABLE:
        from src.experiments.exp1_induction_heads import default_variable_geometry

        key_len, blocks, block_len = default_variable_geometry(seq_len)
        spec = TaskSpec.variable(
            vocab_size=vocab_size,
            seq_len=seq_len,
            key_len=key_len,
            copy_blocks=blocks,
            copy_block_len=block_len,
        )
    else:
        spec = TaskSpec.periodic(vocab_size=vocab_size, seq_len=seq_len)
    dataset, _ = task_datasets(spec, num_sequences, 1, seed)
    loader = DataLoader(dataset, batch_size=64, shuffle=False)

    with torch.no_grad():
        for x, _ in loader:
            x = x.to(DEVICE)
            model(x, record_attn=False)

    handle.remove()

    activations = torch.cat(captured, dim=0).reshape(-1, d_model)
    if activations.size(0) > num_samples:
        activations = activations[:num_samples]
    return activations


def checkpoint_provenance(checkpoint_path: Path) -> dict[str, Any]:
    """What the activation source actually is, for the SAE manifest.

    The SAE's own metrics say nothing about the model whose residual stream
    they describe. This records the checkpoint's format, architecture, seed,
    epoch and commit, so a Rung 5 number quoted in the writeup can be traced
    to the Rung 1 model it came from. A rolling checkpoint carries these
    facts; a plain ``--save-model`` state_dict does not, and the record says
    ``unknown`` rather than inventing them.
    """
    raw = torch.load(checkpoint_path, map_location="cpu")
    if not isinstance(raw, dict) or "model" not in raw:
        return {
            "path": str(checkpoint_path),
            "format": "state_dict",
            "seed": None,
            "epoch": -1,
            "task": None,
            "git_sha": "unknown",
            "git_dirty": True,
            "arch": {},
        }
    return {
        "path": str(checkpoint_path),
        "format": "rolling",
        "seed": raw.get("seed"),
        "epoch": int(raw.get("epoch", -1)) + 1,
        "task": raw.get("task"),
        "git_sha": str(raw.get("git_sha") or "unknown"),
        "git_dirty": bool(raw.get("git_dirty", False)),
        "arch": raw.get("arch") or {},
    }


# ---------------------------------------------------------------------------
# Multi-seed headline run
# ---------------------------------------------------------------------------
def run_single_seed(seed: int, args: argparse.Namespace) -> dict[str, float]:
    """Train one SAE end-to-end and return headline metrics for one seed.

    Mirrors main()'s single-seed generate-or-harvest/train/evaluate steps,
    minus plotting — used by `--seeds` to aggregate across seeds via
    `src.experiments.runner.run_seeds`. Works for both the synthetic
    baseline (data generated per-seed) and real-activation harvesting
    (checkpoint fixed, activations harvested with the per-seed rng).
    """
    set_seed(seed)
    if args.activations_from is not None:
        activations = harvest_activations_from_checkpoint(
            checkpoint_path=args.activations_from,
            vocab_size=args.source_vocab_size,
            seq_len=args.source_seq_len,
            d_model=args.source_d_model,
            n_layers=args.source_n_layers,
            n_heads=args.source_n_heads,
            num_samples=args.num_samples,
            seed=seed,
            task=getattr(args, "source_task", "periodic"),
            source_model_seed=getattr(args, "source_model_seed", None),
            source_git_sha=getattr(args, "source_git_sha", None),
            source_epochs=getattr(args, "source_epochs", None),
        )
        d_model = activations.size(1)
        true_features = torch.zeros(activations.size(0), 1)
    else:
        generator = ActivationGenerator(
            d_model=args.d_model,
            n_true_features=args.n_true_features,
            sparsity=args.feature_sparsity,
            seed=seed,
        )
        activations, true_features = generator.generate(args.num_samples)
        d_model = args.d_model

    dataset = TensorDataset(activations, true_features)
    loader = DataLoader(dataset, batch_size=args.batch_size, shuffle=True)

    sae = SparseAutoencoder(d_model=d_model, n_features=args.n_features)
    train_sae(
        model=sae,
        loader=loader,
        epochs=args.epochs,
        lr=args.lr,
        l1_coeff=args.l1_coeff,
        seed=seed,
        resample_dead_every=args.resample_dead_every,
    )
    reconstruction = evaluate_reconstruction(sae, loader)
    feature_analysis = analyze_features(sae, dataset)

    return {
        "reconstruction_mse": reconstruction["mse"],
        "fve": reconstruction["fve"],
        "l0_sparsity": feature_analysis["l0_sparsity"],
        "dead_rate": feature_analysis["dead_rate"],
        "never_fires_rate": feature_analysis["never_fires_rate"],
        # Reported by the seed that actually built the SAE. main() used to build
        # a throwaway SparseAutoencoder(args.d_model, args.n_features) purely to
        # call count_parameters on it — and with --activations-from the real
        # dimension comes from the source checkpoint, not from --d-model, so
        # that probe reported the parameter count of an SAE that was never
        # trained. The multi-seed manifest then carried a number that described
        # a different model than the one that produced the metrics.
        "n_parameters": count_parameters(sae),
        "d_model": float(d_model),
    }


def _manifest_args(args: argparse.Namespace) -> dict[str, Any]:
    """The recorded config: every flag except the seed *list*."""
    return {k: v for k, v in vars(args).items() if k != "seeds"}


def _resolved_manifest_path(args: argparse.Namespace) -> Path:
    """Where this run's (multi-seed) manifest goes."""
    return resolve_manifest_path(
        "exp5_sae_dashboard",
        Path("results") / "exp5_sae_dashboard.json",
        args.manifest_path,
        args.quick,
    )


def _source_provenance(args: argparse.Namespace) -> dict[str, Any] | None:
    """The activation checkpoint this run read, when it read one."""
    if args.activations_from is None:
        return None
    return {"checkpoints": [checkpoint_provenance(Path(args.activations_from))]}


def _write_seed_manifest(
    args: argparse.Namespace,
    seed: int,
    metrics: dict[str, float],
    wall_clock_seconds: float,
) -> Path:
    """Write the per-seed recovery manifest of a multi-seed run."""
    manifest_path = per_seed_manifest_path(_resolved_manifest_path(args), seed)
    manifest = ResultsManifest.from_run(
        experiment="exp5_sae_dashboard",
        seeds=[seed],
        args=_manifest_args(args),
        per_seed_metrics=[metrics],
        aggregate=aggregate_metrics([metrics]),
        wall_clock_seconds=wall_clock_seconds,
        device=str(DEVICE),
        n_parameters=int(metrics["n_parameters"]),
        notes=(
            "One seed of a multi-seed run, written when the seed finished "
            "(recovery artifact; the multi-seed manifest is the record)."
        ),
    )
    provenance = _source_provenance(args)
    if provenance:
        manifest.source_provenance = provenance
    manifest.save(manifest_path)
    logger.info(f"Saved seed {seed} recovery manifest to {manifest_path}")
    return manifest_path


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    """exp5's CLI, extracted from main() so tests can pin the flag contract
    (same pattern as exp1/exp2/exp4)."""
    parser = argparse.ArgumentParser(description="Rung 5: Sparse autoencoder feature dashboard")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument("--d-model", type=int, default=64, help="Activation dimension")
    parser.add_argument(
        "--n-features",
        type=int,
        default=512,
        help="SAE dictionary size (4-8x d_model recommended)",
    )
    parser.add_argument(
        "--n-true-features",
        type=int,
        default=20,
        help="Number of ground-truth features in synthetic data",
    )
    parser.add_argument(
        "--feature-sparsity",
        type=float,
        default=0.05,
        help="True feature sparsity (lower = sparser)",
    )
    parser.add_argument("--epochs", type=int, default=1000, help="SAE training epochs")
    parser.add_argument("--lr", type=float, default=1e-3, help="Learning rate")
    parser.add_argument(
        "--l1-coeff",
        type=float,
        default=1e-3,
        help="L1 sparsity coefficient",
    )
    parser.add_argument(
        "--resample-dead-every",
        type=int,
        default=0,
        help="Resample dead features every N epochs (ADR-0043); 0 is off",
    )
    parser.add_argument(
        "--num-samples",
        type=int,
        default=50000,
        help="Number of activation samples",
    )
    parser.add_argument("--batch-size", type=int, default=256, help="Batch size")
    parser.add_argument(
        "--quick", action="store_true", help="Quick test with fewer samples and epochs"
    )
    parser.add_argument(
        "--seeds",
        type=str,
        default=None,
        help=(
            "Comma-separated seeds (e.g. '0,1,2'). If set, runs the full "
            "train+evaluate pipeline once per seed, saves a "
            "results/exp5_sae_dashboard.json manifest, and skips plotting."
        ),
    )
    parser.add_argument(
        "--manifest-path",
        type=str,
        default=None,
        help=(
            "Explicit results/*.json path for the multi-seed manifest "
            "(default: results/exp5_sae_dashboard.json). The --seeds "
            "branch reads this; without the flag the branch crashed on an "
            "undefined attribute, so the real-activation cascade run had "
            "no way to route its manifest off the flagship file."
        ),
    )
    parser.add_argument(
        "--activations-from",
        type=Path,
        default=None,
        help=(
            "Path to a trained induction-heads checkpoint "
            "(exp1_induction_heads.py --save-model output, typically "
            "figures/exp1_trained_model.pt). Harvests real residual-stream "
            "activations instead of the synthetic ActivationGenerator "
            "baseline; requires --source-* to match how it was trained."
        ),
    )
    parser.add_argument(
        "--source-vocab-size",
        type=int,
        default=2048,
        help="Checkpoint's vocab-size (must match training config)",
    )
    parser.add_argument(
        "--source-seq-len",
        type=int,
        default=24,
        help="Checkpoint's seq-len (must match training config)",
    )
    parser.add_argument(
        "--source-d-model",
        type=int,
        default=32,
        help="Checkpoint's d-model (must match training config)",
    )
    parser.add_argument(
        "--source-n-layers",
        type=int,
        default=2,
        help="Checkpoint's n-layers (must match training config)",
    )
    parser.add_argument(
        "--source-n-heads",
        type=int,
        default=4,
        help="Checkpoint's n-heads (must match training config)",
    )
    parser.add_argument(
        "--source-task",
        choices=["periodic", "variable"],
        default="periodic",
        help=(
            "The task the checkpoint was trained on. The harvested "
            "activations must come from that task: a model trained on the "
            "variable-distance task has never seen a periodic sequence."
        ),
    )
    parser.add_argument(
        "--source-model-seed",
        type=int,
        default=None,
        help=(
            "The seed of the model the checkpoint came from (the seed in "
            "its filename), not the SAE seed in --seeds. When set, the "
            "checkpoint's recorded seed must match."
        ),
    )
    parser.add_argument(
        "--source-git-sha",
        type=str,
        default=None,
        help=(
            "The git commit that trained the checkpoint (from exp1's "
            "manifest). When set, the checkpoint's recorded git_sha must "
            "match; a checkpoint from another commit is refused."
        ),
    )
    parser.add_argument(
        "--source-epochs",
        type=int,
        default=None,
        help=(
            "The epoch exp1 finished at (from exp1's manifest). When set, "
            "the checkpoint's recorded epoch must match; a stale rolling "
            "checkpoint is refused."
        ),
    )
    return parser


def main() -> None:
    FIGURES_DIR.mkdir(exist_ok=True)
    parser = build_parser()
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )

    if args.quick:
        args.num_samples = 5000
        args.epochs = 200
        logger.info("QUICK MODE: samples=5000, epochs=200")

    logger.info(f"Device: {DEVICE}")
    logger.info(f"Arguments: {vars(args)}")

    set_seed(args.seed)

    if args.seeds:
        seeds = parse_seeds(args.seeds)
        logger.info(
            f"MULTI-SEED MODE: {len(seeds)} seeds {seeds} "
            f"(activations_from={args.activations_from}, skipping plots)"
        )

        def _on_seed(seed: int, metrics: dict[str, float], wall_clock_seconds: float) -> None:
            _write_seed_manifest(args, seed, metrics, wall_clock_seconds)

        result = run_seeds(lambda s: run_single_seed(s, args), seeds, on_seed=_on_seed)
        # Parameter count comes from the seeds themselves (see run_single_seed),
        # not from a throwaway probe: with --activations-from the real d_model is
        # the source checkpoint's, not --d-model.
        #
        # `result.per_seed` is a *list* of per-seed metric dicts (SeedAggregate),
        # not a mapping: the old code called `.values()` on it and crashed with
        # `AttributeError: 'list' object has no attribute 'values'` — after the
        # whole SAE had been trained, which is exactly the path the Rung 5
        # cascade takes (`--activations-from ... --seeds 42`).
        probe_params = [m["n_parameters"] for m in result.per_seed if "n_parameters" in m]
        manifest = ResultsManifest.from_run(
            experiment="exp5_sae_dashboard",
            seeds=seeds,
            args=_manifest_args(args),
            per_seed_metrics=result.per_seed,
            aggregate=result.aggregate,
            wall_clock_seconds=result.wall_clock_seconds,
            device=str(DEVICE),
            n_parameters=int(probe_params[0]) if probe_params else None,
        )
        provenance = _source_provenance(args)
        if provenance:
            manifest.source_provenance = provenance
        manifest_path = _resolved_manifest_path(args)
        manifest.save(manifest_path)
        logger.info(f"Saved multi-seed manifest to {manifest_path}")
        for key in result.aggregate:
            logger.info(f"  {key}: {result.summary_line(key)}")
        return

    if args.activations_from is not None:
        logger.info(f"Harvesting real activations from {args.activations_from}")
        activations = harvest_activations_from_checkpoint(
            checkpoint_path=args.activations_from,
            vocab_size=args.source_vocab_size,
            seq_len=args.source_seq_len,
            d_model=args.source_d_model,
            n_layers=args.source_n_layers,
            n_heads=args.source_n_heads,
            num_samples=args.num_samples,
            seed=args.seed,
            task=getattr(args, "source_task", "periodic"),
            source_model_seed=getattr(args, "source_model_seed", None),
        )
        args.d_model = activations.size(1)  # match the harvested activations exactly
        true_features = torch.zeros(activations.size(0), 1)  # no ground truth for real data
        logger.info(
            f"Harvested {activations.size(0)} real activation samples "
            f"(d_model={args.d_model}) from {args.activations_from}"
        )
    else:
        generator = ActivationGenerator(
            d_model=args.d_model,
            n_true_features=args.n_true_features,
            sparsity=args.feature_sparsity,
            seed=args.seed,
        )
        activations, true_features = generator.generate(args.num_samples)
        logger.info(
            f"Generated {args.num_samples} SYNTHETIC activation samples with "
            f"{args.n_true_features} ground-truth features "
            f"(sparsity={args.feature_sparsity})"
        )

    dataset = TensorDataset(activations, true_features)
    loader = DataLoader(dataset, batch_size=args.batch_size, shuffle=True)

    # Train SAE
    sae = SparseAutoencoder(
        d_model=args.d_model,
        n_features=args.n_features,
    )
    n_params = sum(p.numel() for p in sae.parameters())
    mult = f"{args.n_features / args.d_model:.1f}x"
    logger.info(f"SAE parameters: {n_params:,} (dict multiplier: {mult})")

    train_sae(
        model=sae,
        loader=loader,
        epochs=args.epochs,
        lr=args.lr,
        l1_coeff=args.l1_coeff,
        seed=args.seed,
        resample_dead_every=args.resample_dead_every,
    )

    # Evaluate
    reconstruction = evaluate_reconstruction(sae, loader)
    feature_analysis = analyze_features(sae, dataset)

    source_label = "REAL" if args.activations_from is not None else "SYNTHETIC"
    file_suffix = "_real" if args.activations_from is not None else ""

    logger.info("=" * 60)
    logger.info(f"SAE Evaluation ({source_label} activations)")
    logger.info("=" * 60)
    logger.info(f"Reconstruction MSE: {reconstruction['mse']:.6f}")
    logger.info(f"Fraction of variance explained: {reconstruction['fve']:.4f}")
    logger.info(f"L0 sparsity: {feature_analysis['l0_sparsity']:.2f} / {args.n_features}")
    logger.info(
        f"Dead features: {feature_analysis['dead_features']} / "
        f"{feature_analysis['total_features']} "
        f"({feature_analysis['dead_rate']:.1%})"
    )
    if args.activations_from is not None:
        logger.info(
            "Compare against the synthetic baseline (make reproduce-sae, no "
            "--activations-from) -- the gap between real and synthetic "
            "numbers is the honest finding this upgrade exists to produce."
        )

    # Plot (real-activation runs get a distinct filename so they don't
    # silently overwrite the synthetic baseline's figures)
    plot_sparsity_tradeoff(
        feature_analysis["feature_frequency"],
        save_path=FIGURES_DIR / f"exp5_sparsity_tradeoff{file_suffix}.png",
    )
    plot_feature_histogram(
        feature_analysis,
        save_path=FIGURES_DIR / f"exp5_feature_histogram{file_suffix}.png",
    )

    # Interpret results
    # Interpret results. These are independent diagnostics, not an if/elif/else
    # chain: with the old `elif`, a good-FVE SAE that also had a high dead rate
    # was reported only as a failure and its variance capture was never stated
    # — and the "Next steps" shopping list below fired even for a perfectly
    # good SAE.
    if feature_analysis["dead_rate"] > 0.5:
        logger.warning(
            f"High dead feature rate ({feature_analysis['dead_rate']:.1%}). "
            "Try: lower l1_coeff, larger batch size, or BatchTopK variant."
        )
    else:
        logger.info(f"✓ Dead feature rate healthy ({feature_analysis['dead_rate']:.1%}).")

    if reconstruction["fve"] > 0.9:
        logger.info(f"✓ SAE captures {reconstruction['fve']:.1%} of activation variance.")
    else:
        logger.info(
            f"SAE captures only {reconstruction['fve']:.1%} of variance. "
            "Try increasing n_features or training longer."
        )

    if feature_analysis["l0_sparsity"] < args.n_features * 0.1:
        logger.info("✓ SAE achieves good sparsity (L0 < 10% of dict size).")

    logger.info("")
    logger.info(
        "Next steps for a production-quality dashboard live in "
        "portfolio/RESULTS.md (Rung 5) and the v1.0 milestone, not in the run log."
    )


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Rung 6 — Capstone: Train & Reverse-Engineer a Decoder-Only Transformer.

Trains a decoder-only transformer on TWO tasks simultaneously:
1. Modular Addition (P=113) — Grokking / Fourier reverse-engineering
2. Induction Heads (repeated random tokens) — K-composition diagnostic

Reverse-engineering performed here:
- Fourier decomposition of the modular-addition embeddings
- K-composition diagnostic for induction heads

Usage:
    python -m src.experiments.exp6_capstone --config configs/capstone.yaml --seeds 0,1,2
    # or a short probe arm (no figures written, probe manifest only):
    python -m src.experiments.exp6_capstone --seed 0 --steps 500 --warmup-steps 100 \
        --manifest-path results/probe_capstone_ab_control.json

Output:
    - results/<manifest>.json (manifest; filename from the config or --manifest-path)
    - checkpoints/exp6_capstone_seed{N}_step{M}.pt (when checkpoint_every > 0)
    - Console: per-task accuracy, Fourier k90/k99, K-composition

Deliberately NOT implemented here, despite an earlier version of this
docstring promising it: SAE feature extraction (that is `exp5_sae_dashboard`)
and activation/path patching (`exp4_circuit_patching`). The capstone trains
the shared model; the interpretability tools stay in their own modules and are
run against its checkpoints. No figure files are written by this module.
"""

import argparse
import logging
import math
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any, Optional

import numpy as np
import torch
import torch.nn.functional as F  # noqa: N812
import yaml
from torch import nn
from torch.utils.data import DataLoader, TensorDataset
from tqdm import tqdm

from src.experiments.exp2_grokking import fourier_energy_sparsity
from src.experiments.runner import parse_seeds, run_seeds
from src.models.decoder_only_transformer import DecoderOnlyTransformer
from src.reproducibility import set_seed
from src.results import ResultsManifest, count_parameters

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
FIGURES_DIR = Path("figures")
RESULTS_DIR = Path("results")
CHECKPOINTS_DIR = Path("checkpoints")

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")


# ---------------------------------------------------------------------------
# Data: Modular Addition + Induction (Round-Robin DataLoaders)
# ---------------------------------------------------------------------------
def make_modular_addition_data(
    modulus: int,
    train_fraction: float,
    seq_len: int,
    seed: int = 42,
    vocab_offset: int = 0,
) -> tuple[TensorDataset, TensorDataset]:
    """Generate modular addition task (a + b mod P) padded to seq_len.

    With ``vocab_offset == 0`` (frozen control) ids are ``0..P-1`` with
    ``pad_id == modulus`` — the pad-collision regime. With
    ``vocab_offset > 0`` (retune Arm A) ids relocate to the dedicated
    range ``[offset, offset+P)`` with pad at ``offset+P``, disjoint
    from induction ids ``[0, induction_vocab)``.
    """
    rng = np.random.default_rng(seed)

    all_pairs = [(a, b) for a in range(modulus) for b in range(modulus)]
    rng.shuffle(all_pairs)

    split_idx = int(len(all_pairs) * train_fraction)
    train_pairs = all_pairs[:split_idx]
    val_pairs = all_pairs[split_idx:]

    def _to_tensor(pairs: list[Any]) -> tuple[torch.Tensor, torch.Tensor]:
        a = torch.tensor([p[0] for p in pairs], dtype=torch.long) + vocab_offset
        b = torch.tensor([p[1] for p in pairs], dtype=torch.long) + vocab_offset
        target = (a - vocab_offset + b - vocab_offset) % modulus
        # Create sequences of length seq_len: [a, b, pad, pad, ...]
        # Target is only at position 1 (after b), rest are ignored via loss masking
        pad_id = vocab_offset + modulus  # dedicated pad, no induction collision
        x = torch.full((len(pairs), seq_len), pad_id, dtype=torch.long)
        x[:, 0] = a
        x[:, 1] = b
        # Language modeling format: input = x[:-1], target = x[1:]
        # But we only care about predicting at position 1 (after seeing a, b)
        return x, target

    train_x, train_y = _to_tensor(train_pairs)
    val_x, val_y = _to_tensor(val_pairs)

    # Language modeling: input = tokens[:-1], target = tokens[1:]
    # For modular: we want to predict target at position 1 (after a, b)
    # So input is [:, :-1], target is [:, 1:]
    # But we'll mask loss to only care about position 1
    train_x_lm = train_x[:, :-1]
    train_y_lm = train_x[:, 1:]
    val_x_lm = val_x[:, :-1]
    val_y_lm = val_x[:, 1:]

    return (
        TensorDataset(train_x_lm, train_y_lm, train_y),  # Include original target for masking
        TensorDataset(val_x_lm, val_y_lm, val_y),
    )


def make_repeated_token_data(
    vocab_size: int = 2048,
    seq_len: int = 128,
    num_train: int = 8192,
    num_val: int = 1024,
    prefix_ratio: float = 0.5,
    seed: int = 42,
) -> tuple[TensorDataset, TensorDataset]:
    """Generate sequences with repeated prefix to induce induction heads."""
    prefix_len = max(2, int(seq_len * prefix_ratio))

    rng = np.random.default_rng(seed)

    def _generate(n: int) -> torch.Tensor:
        sequences = []
        for _ in range(n):
            prefix = rng.integers(0, vocab_size, size=prefix_len).tolist()
            tokens = prefix.copy()
            while len(tokens) < seq_len:
                tokens.append(tokens[len(tokens) % prefix_len])
            sequences.append(tokens[:seq_len])
        return torch.tensor(sequences, dtype=torch.long)

    train_ids = _generate(num_train)
    val_ids = _generate(num_val)

    # Language modeling: input = tokens[:-1], target = tokens[1:]
    train_x = train_ids[:, :-1]
    train_y = train_ids[:, 1:]
    val_x = val_ids[:, :-1]
    val_y = val_ids[:, 1:]

    return (
        TensorDataset(train_x, train_y),
        TensorDataset(val_x, val_y),
    )


class RoundRobinDataLoader:
    """Iterates over multiple dataloaders in round-robin fashion."""

    def __init__(self, dataloaders: list[DataLoader[Any]]):
        self.dataloaders = dataloaders
        self.iterators = [iter(dl) for dl in dataloaders]
        self.lengths = [len(dl) for dl in dataloaders]
        self.total_batches = sum(self.lengths)
        self._cursor = 0

    def __iter__(self) -> "RoundRobinDataLoader":
        self.iterators = [iter(dl) for dl in self.dataloaders]
        self._cursor = 0
        return self

    def __next__(self) -> tuple[Any, ...]:
        # True round-robin: resume from the cursor so successive calls
        # alternate across loaders instead of draining loader 0 first.
        # Exhausted iterators are skipped; StopIteration when all are done.
        for _ in range(len(self.iterators)):
            it = self.iterators[self._cursor]
            self._cursor = (self._cursor + 1) % len(self.iterators)
            try:
                batch = next(it)
            except StopIteration:
                continue
            # Add task_id to batch for loss masking
            # batch can be tuple or list from DataLoader
            batch = tuple(batch) if isinstance(batch, list) else batch
            if isinstance(batch, tuple) and len(batch) == 3:
                # Modular addition: (x, y, target) - task_id = 0
                x, y, target = batch
                return x, y, target, 0
            # Induction: (x, y) - task_id = 1
            x, y = batch[:2]
            return x, y, None, 1
        raise StopIteration

    def __len__(self) -> int:
        return self.total_batches


def make_mixed_dataloaders(
    cfg: dict[str, Any],
    seed: int,
) -> tuple[RoundRobinDataLoader, RoundRobinDataLoader]:
    """Create round-robin dataloaders for both tasks."""
    mod_cfg = cfg["task"]["modular"]
    ind_cfg = cfg["task"]["induction"]
    train_cfg = cfg["training"]

    seq_len = ind_cfg["seq_len"]
    vocab_offset = int(mod_cfg.get("vocab_offset", 0))
    model_vocab_size = (
        ind_cfg["vocab_size"] + mod_cfg["modulus"] + 10
    )
    if vocab_offset < 0 or vocab_offset + mod_cfg["modulus"] + 1 > model_vocab_size:
        raise ValueError(
            f"vocab offset {vocab_offset} with modulus {mod_cfg['modulus']} "
            f"does not fit in vocab_size {model_vocab_size} — "
            "refusing to silently wrap ids."
        )
    if vocab_offset != 0 and vocab_offset < ind_cfg["vocab_size"]:
        raise ValueError(
            f"vocab offset {vocab_offset} overlaps induction ids "
            f"[0, {ind_cfg['vocab_size']}) — use 0 (control) or "
            f">= induction vocab_size (dedicated range)."
        )

    # Modular addition data (padded to induction seq_len)
    mod_train, mod_val = make_modular_addition_data(
        modulus=mod_cfg["modulus"],
        train_fraction=mod_cfg["train_fraction"],
        seq_len=seq_len,
        seed=seed,
        vocab_offset=vocab_offset,
    )

    # Induction data
    ind_train, ind_val = make_repeated_token_data(
        vocab_size=ind_cfg["vocab_size"],
        seq_len=ind_cfg["seq_len"],
        num_train=ind_cfg["num_train"],
        num_val=ind_cfg["num_val"],
        prefix_ratio=ind_cfg["prefix_ratio"],
        seed=seed + 1000,
    )

    batch_size = train_cfg["batch_size"]
    mod_train_loader = DataLoader(mod_train, batch_size=batch_size, shuffle=True, drop_last=True)
    mod_val_loader = DataLoader(mod_val, batch_size=batch_size, shuffle=False)
    ind_train_loader = DataLoader(ind_train, batch_size=batch_size, shuffle=True, drop_last=True)
    ind_val_loader = DataLoader(ind_val, batch_size=batch_size, shuffle=False)

    train_loader = RoundRobinDataLoader([mod_train_loader, ind_train_loader])
    val_loader = RoundRobinDataLoader([mod_val_loader, ind_val_loader])

    return train_loader, val_loader


# ---------------------------------------------------------------------------
# Instrumentation: Fourier Analysis (Modular Addition)
# ---------------------------------------------------------------------------
def fourier_decomposition(
    embeddings: torch.Tensor,  # [P, d_model]
    modulus: int,
) -> dict[str, Any]:
    """Decompose embeddings into Fourier basis.

    Returns dict with:
    - 'fourier_coeffs': [P, d_model] complex coefficients
    - 'fourier_magnitudes': [P, d_model] magnitudes
    - 'dominant_frequencies': top-k frequencies per neuron

    Instrumentation never participates in autograd: the training loop passes
    a live `model.embed.weight` slice (requires_grad=True), so detach at the
    boundary. Without this, the first `fourier_every` step crashes with
    `RuntimeError: Can't call numpy() on Tensor that requires grad`
    (step 500 of the frozen shakedown).
    """
    embeddings = embeddings.detach()
    P = embeddings.shape[0]

    # DFT matrix
    freqs = torch.arange(P, device=embeddings.device, dtype=embeddings.dtype)
    t = torch.arange(P, device=embeddings.device, dtype=embeddings.dtype)
    basis = torch.exp(-2j * math.pi * torch.outer(freqs, t) / P) / math.sqrt(P)

    # Decompose each neuron - cast embeddings to complex for matmul with complex basis
    embeddings_c = embeddings.to(torch.complex64)
    coeffs = basis @ embeddings_c  # [P, d_model]
    magnitudes = coeffs.abs()

    # Dominant frequencies per neuron
    top_k = min(5, P)
    dominant_freqs = magnitudes.topk(top_k, dim=0).indices.cpu().numpy()
    dominant_mags = magnitudes.topk(top_k, dim=0).values.cpu().numpy()

    return {
        "fourier_coeffs": coeffs.cpu().numpy(),
        "fourier_magnitudes": magnitudes.cpu().numpy(),
        "dominant_frequencies": dominant_freqs,
        "dominant_magnitudes": dominant_mags,
    }


def analyze_neuron_fourier_energy(
    fourier_magnitudes: np.ndarray,  # [P, d_model]
    modulus: int,
) -> dict[str, Any]:
    """Compute sparsity metrics: k_90, k_99 per neuron."""
    k_90_list = []
    k_99_list = []

    for i in range(fourier_magnitudes.shape[1]):
        mags = fourier_magnitudes[:, i]
        sorted_mags = np.sort(mags)[::-1]
        cumsum = np.cumsum(sorted_mags**2)
        total = cumsum[-1]

        k_90 = np.searchsorted(cumsum, 0.9 * total) + 1
        k_99 = np.searchsorted(cumsum, 0.99 * total) + 1

        k_90_list.append(k_90)
        k_99_list.append(k_99)

    return {
        "k_90_mean": float(np.mean(k_90_list)),
        "k_90_std": float(np.std(k_90_list)),
        "k_90_min": int(np.min(k_90_list)),
        "k_90_max": int(np.max(k_90_list)),
        "k_99_mean": float(np.mean(k_99_list)),
        "k_99_std": float(np.std(k_99_list)),
        "k_99_min": int(np.min(k_99_list)),
        "k_99_max": int(np.max(k_99_list)),
    }


# ---------------------------------------------------------------------------
# Instrumentation: K-Composition (Induction Heads)
# ---------------------------------------------------------------------------
KCOMP_VACUOUS = False

try:
    from src.experiments.exp1_induction_heads import (
        diagnose_induction_formation as _diagnose_induction_formation,
    )
    from src.experiments.exp1_induction_heads import (
        k_composition_scores as _k_composition_scores,
    )
except ImportError:  # pragma: no cover - exp1 is always present in-repo
    _k_composition_scores = None  # type: ignore[assignment]
    _diagnose_induction_formation = None  # type: ignore[assignment]


def compute_k_composition_scores(
    model: DecoderOnlyTransformer,
    dataloader: Iterable[Any],
    num_batches: int = 10,
) -> dict[str, Any]:
    """Compute K-composition scores for induction head detection.

    Real port of the exp1 detector (`induction_detection.k_composition_scores`):
    collects per-layer ``attn_probs`` from the model cache on induction
    batches only (``task_id == 1``; modular batches carry no induction
    structure) and scores adjacent layer pairs with
    ``exp1_induction_heads.k_composition_scores``. Returns per-head
    ``L{L}H{H}`` max-over-pairs scores plus ``_diagnosis`` metadata
    (Step 1 duplicate mass, Step 2 best pair). Never returns vacuous
    zeros as measurements: when no induction batch is seen the dict
    carries ``_vacuous: True`` and callers must not plot it as a result.
    """
    global KCOMP_VACUOUS
    model.eval()
    patterns_per_layer: dict[int, list[torch.Tensor]] = {}
    seen_induction = 0

    with torch.no_grad():
        for batch_idx, batch in enumerate(dataloader):
            if batch_idx >= num_batches:
                break
            if isinstance(batch, tuple) and len(batch) == 4:
                x, _y, _mod_target, task_id = batch
                tid = task_id.item() if isinstance(task_id, torch.Tensor) else task_id
                if tid != 1:
                    continue
            else:
                x = batch[0] if isinstance(batch, (tuple, list)) else batch
            x = x.to(DEVICE)

            _logits, cache = model(x, return_cache=True)
            assert cache is not None
            for layer_idx in range(model.n_layers):
                key = f"blocks.{layer_idx}.attn.attn_probs"
                if key in cache:
                    patterns_per_layer.setdefault(layer_idx, []).append(
                        cache[key].detach().cpu()
                    )
            seen_induction += 1

    if seen_induction == 0 or len(patterns_per_layer) < 2:
        KCOMP_VACUOUS = True
        logger.warning(
            "K-comp: no induction batches (or <2 layers with patterns) — "
            "returning vacuous marker, not a measurement."
        )
        return {"_vacuous": True}

    KCOMP_VACUOUS = False
    layers = sorted(patterns_per_layer)
    stacked = {
        li: torch.cat(patterns_per_layer[li], dim=0) for li in layers
    }
    # Score every adjacent pair; keep per-head max over pairs.
    best: dict[str, float] = {}
    best_pair_score = 0.0
    for a, b in zip(layers, layers[1:]):
        p0, p1 = stacked[a], stacked[b]
        n = min(p0.shape[0], p1.shape[0])
        comp = _k_composition_scores(p0[:n].to(DEVICE), p1[:n].to(DEVICE))
        best_pair_score = max(best_pair_score, float(comp.max()))
        for h1 in range(comp.shape[1]):
            k = f"L{b}H{h1}"
            best[k] = max(best.get(k, 0.0), float(comp[:, h1].max()))

    diag = _diagnose_induction_formation(
        [stacked[layers[0]].to(DEVICE), stacked[layers[1]].to(DEVICE)]
    )
    best["_diagnosis_step1_max"] = float(max(diag["step1_l0_duplicate_mass"] or [0.0]))
    best["_diagnosis_step2"] = float(diag["step2_k_composition"])
    pair = f"L{layers[0]}H{diag['best_l0_head']}-L{layers[1]}H{diag['best_l1_head']}"
    best["_diagnosis_best_pair"] = pair  # type: ignore[assignment]  # a label
    return best


# ---------------------------------------------------------------------------
# Instrumentation: Activation Harvesting for SAE
# ---------------------------------------------------------------------------
def harvest_activations(
    model: DecoderOnlyTransformer,
    dataloader: DataLoader[Any],
    hooks: list[str],
    max_tokens: int = 10000,
) -> dict[str, torch.Tensor]:
    """Harvest activations from specified hooks for SAE training."""
    model.eval()
    activations: dict[str, list[torch.Tensor]] = {hook: [] for hook in hooks}

    handles = []

    def make_hook(name: str) -> Callable[..., None]:
        def hook_fn(module: nn.Module, input_: Any, output: Any) -> None:
            if isinstance(output, tuple):
                output = output[0]
            activations[name].append(output.detach().cpu())
        return hook_fn

    for hook_name in hooks:
        if hasattr(model, hook_name):
            handle = getattr(model, hook_name).register_forward_hook(
                make_hook(hook_name)
            )
            handles.append(handle)
        else:
            # Try to find in blocks (DecoderOnlyTransformer.blocks;
            # accept legacy .layers alias if present).
            _blocks = getattr(model, "blocks", getattr(model, "layers", []))
            for layer in _blocks:
                if hasattr(layer, hook_name):
                    handle = getattr(layer, hook_name).register_forward_hook(
                        make_hook(hook_name)
                    )
                    handles.append(handle)
                    break

    total_tokens = 0
    with torch.no_grad():
        for batch in dataloader:
            # Accept both RoundRobinDataLoader 4-tuples (x, y, target, task_id)
            # and plain DataLoader 2-tuples (x, y).
            if isinstance(batch, tuple) and len(batch) == 4:
                x, y, _mod_target, _task_id = batch
            else:
                x, y = batch[:2]
            if total_tokens >= max_tokens:
                break
            x = x.to(DEVICE)
            _ = model(x)
            total_tokens += x.shape[0] * x.shape[1]

    for h in handles:
        h.remove()

    # Concatenate
    result = {}
    for hook_name, acts in activations.items():
        if acts:
            result[hook_name] = torch.cat(acts, dim=0)  # [N, d_model]

    return result


# ---------------------------------------------------------------------------
# Training Loop
# ---------------------------------------------------------------------------
def train_single_seed(
    cfg: dict[str, Any],
    seed: int,
    resume_step: int = 0,
    checkpoint_dir: Optional[Path] = None,
    wandb_run: Any = None,
    log_wandb_metrics: Any = None,
    log_wandb_artifact: Any = None,
) -> dict[str, float]:
    """Train capstone model for a single seed.

    Returns final metrics dict for runner aggregation.
    """
    set_seed(seed)

    train_cfg = cfg["training"]
    model_cfg = cfg["model"]
    inst_cfg = cfg["instrumentation"]

    # Checkpoint period. 0 is the natural "never" sentinel, and the loop used
    # to evaluate `step % cfg["checkpoint_every"]` unconditionally, so a config
    # with 0 raised ZeroDivisionError on step 0 — after the model, optimizer
    # and data loaders had already been built, i.e. after all the setup cost.
    # A negative period is a config typo, not a silent skip.
    checkpoint_every = cfg.get("checkpoint_every", 0)
    if checkpoint_every < 0:
        raise ValueError(
            f"checkpoint_every must be >= 0 (0 disables checkpointing), got {checkpoint_every}"
        )
    if checkpoint_every == 0:
        logger.info("checkpoint_every=0 — checkpointing disabled for this run.")
    elif checkpoint_dir:
        # Before training: a missing folder used to surface at the first save, an hour into a run.
        checkpoint_dir.mkdir(parents=True, exist_ok=True)

    # Evaluation cadence. This used to be a bare `step % 1000`, so any run
    # shorter than 1000 steps (--quick, and every probe arm) never evaluated at
    # all and reported its initial, pre-training metrics as final.
    eval_every = max(1, int(train_cfg.get("eval_every", min(1000, train_cfg["steps"]))))

    # Create model
    model = DecoderOnlyTransformer(
        vocab_size=cfg["task"]["induction"]["vocab_size"]
        + cfg["task"]["modular"]["modulus"]
        + 10,
        d_model=model_cfg["d_model"],
        n_layers=model_cfg["n_layers"],
        n_heads=model_cfg["n_heads"],
        d_mlp=model_cfg["d_mlp"],
        dropout=model_cfg["dropout"],
        rotary_base=model_cfg["rotary_base"],
        rmsnorm_eps=model_cfg["rmsnorm_eps"],
    ).to(DEVICE)

    # Optimizer & Scheduler
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=train_cfg["lr"],
        weight_decay=train_cfg["weight_decay"],
    )

    def lr_lambda(step: int) -> float:
        if step < train_cfg["warmup_steps"]:
            return float(step / train_cfg["warmup_steps"])
        progress = (step - train_cfg["warmup_steps"]) / (
            train_cfg["steps"] - train_cfg["warmup_steps"]
        )
        return 0.5 * (1 + math.cos(math.pi * progress))

    scheduler = torch.optim.lr_scheduler.LambdaLR(optimizer, lr_lambda)

    # Resume from checkpoint if provided
    start_step = 0
    if resume_step > 0 and checkpoint_dir:
        ckpt_path = checkpoint_dir / f"exp6_capstone_seed{seed}_step{resume_step}.pt"
        if ckpt_path.exists():
            ckpt = torch.load(ckpt_path, map_location=DEVICE)
            model.load_state_dict(ckpt["model"])
            optimizer.load_state_dict(ckpt["optimizer"])
            scheduler.load_state_dict(ckpt["scheduler"])
            start_step = ckpt["step"]
            logger.info(f"Resumed seed {seed} from step {start_step}")
        else:
            logger.warning(
                f"RESUME: checkpoint {ckpt_path} not found — starting fresh"
            )
    elif resume_step > 0:
        logger.warning(
            "RESUME: --resume passed without --save-model "
            "(no checkpoint_dir) — starting fresh"
        )

    # Data
    train_loader, val_loader = make_mixed_dataloaders(cfg, seed)

    # Training loop
    model.train()
    step = start_step
    pbar = tqdm(total=train_cfg["steps"], initial=start_step, desc=f"Seed {seed}")

    mod_weight = train_cfg.get("modular_weight", 1.0)
    ind_weight = train_cfg.get("induction_weight", 1.0)

    while step < train_cfg["steps"]:
        for batch in train_loader:
            if step >= train_cfg["steps"]:
                break

            x, y, mod_target, task_id = batch
            x = x.to(DEVICE)
            y = y.to(DEVICE)

            optimizer.zero_grad()
            logits, _ = model(x)

            # Compute loss with task-specific masking
            if task_id == 0:
                # Modular addition: only compute loss at position 1 (predicting target after a, b)
                # x shape: [batch, seq_len-1], y shape: [batch, seq_len-1]
                # mod_target shape: [batch] - the actual (a+b)%P target
                # We only care about the prediction at position 1 (after seeing a, b)
                raw_loss = F.cross_entropy(logits[:, 1, :], mod_target.to(DEVICE))
                loss = raw_loss * mod_weight
            else:
                # Induction: standard language modeling loss on all positions
                raw_loss = F.cross_entropy(logits.view(-1, logits.size(-1)), y.view(-1))
                loss = raw_loss * ind_weight

            loss.backward()
            torch.nn.utils.clip_grad_norm_(
                model.parameters(), train_cfg["gradient_clip"]
            )
            optimizer.step()
            scheduler.step()

            step += 1
            pbar.update(1)

            # W&B per-step metrics logging
            if wandb_run and log_wandb_metrics:
                metrics_to_log = {
                    f"seed_{seed}/loss": loss.item(),
                    f"seed_{seed}/lr": scheduler.get_last_lr()[0],
                }
                if task_id == 0:
                    metrics_to_log[f"seed_{seed}/modular_loss"] = raw_loss.item()
                else:
                    metrics_to_log[f"seed_{seed}/induction_loss"] = raw_loss.item()
                log_wandb_metrics(wandb_run, metrics_to_log, step=step)

            # Instrumentation checkpoints
            if step % inst_cfg["fourier_every"] == 0:
                # Fourier analysis on modular addition embeddings
                _mod_offset = int(cfg["task"]["modular"].get("vocab_offset", 0))
                _mod_P = cfg["task"]["modular"]["modulus"]
                mod_embeddings = model.embed.weight[
                    _mod_offset : _mod_offset + _mod_P
                ]
                fourier_result = fourier_decomposition(
                    mod_embeddings, cfg["task"]["modular"]["modulus"]
                )
                sparsity = analyze_neuron_fourier_energy(
                    fourier_result["fourier_magnitudes"],
                    cfg["task"]["modular"]["modulus"],
                )
                logger.info(f"Step {step}: Fourier k_99 = {sparsity['k_99_mean']:.1f}")

                # Log Fourier sparsity to W&B
                if wandb_run and log_wandb_metrics:
                    log_wandb_metrics(wandb_run, {
                        f"seed_{seed}/fourier_k_90": sparsity["k_90_mean"],
                        f"seed_{seed}/fourier_k_99": sparsity["k_99_mean"],
                    }, step=step)

            if step % inst_cfg["kcomp_every"] == 0:
                # K-composition on induction data
                kcomp_scores = compute_k_composition_scores(
                    model, val_loader, num_batches=5
                )
                head_scores = [
                    v
                    for k, v in kcomp_scores.items()
                    if not k.startswith("_") and isinstance(v, (int, float))
                ]
                if kcomp_scores.get("_vacuous"):
                    logger.warning(
                        f"Step {step}: K-comp vacuous (no induction signal) — "
                        "not a measurement, not plotted as a result."
                    )
                    max_kcomp = 0.0
                else:
                    max_kcomp = max(head_scores) if head_scores else 0.0
                    logger.info(f"Step {step}: Max K-comp = {max_kcomp:.4f}")

                # Log K-composition to W&B
                if wandb_run and log_wandb_metrics:
                    log_wandb_metrics(wandb_run, {
                        f"seed_{seed}/max_kcomp": max_kcomp,
                    }, step=step)

            # Checkpointing (raw step format, mirroring the resume branch
            # above: keys model/optimizer/scheduler/step. The shared
            # epoch-oriented helper does not apply here — this loop is
            # step-based with no epoch history — so save directly, atomically
            # (tmp + replace) so a kill mid-save keeps the previous valid
            # checkpoint, per the repo's kill-drill durability standard.
            if checkpoint_every and step % checkpoint_every == 0:
                if checkpoint_dir:
                    ckpt_path = checkpoint_dir / f"exp6_capstone_seed{seed}_step{step}.pt"
                    tmp_path = ckpt_path.with_suffix(".tmp")
                    torch.save(
                        {
                            "model": model.state_dict(),
                            "optimizer": optimizer.state_dict(),
                            "scheduler": scheduler.state_dict(),
                            "step": step,
                            "seed": seed,
                        },
                        tmp_path,
                    )
                    tmp_path.replace(ckpt_path)
                    # Log checkpoint as W&B artifact
                    if wandb_run and log_wandb_artifact:
                        log_wandb_artifact(
                            wandb_run,
                            str(ckpt_path),
                            f"capstone-seed{seed}-step{step}",
                            type_="model",
                        )

            # Evaluation
            if step % eval_every == 0:
                model.eval()
                with torch.no_grad():
                    # Quick val pass - handle RoundRobinDataLoader batches.
                    # Per-task split: the mixed mean hides modular movement
                    # (modular and induction loss move apart), so log mod/ind separately.
                    mod_losses: list[float] = []
                    mod_accs: list[float] = []
                    ind_losses: list[float] = []
                    ind_accs: list[float] = []
                    for batch in val_loader:
                        vx, vy, vmod_target, vtask_id = batch
                        vx = vx.to(DEVICE)
                        vy = vy.to(DEVICE)

                        vlogits, _ = model(vx)

                        if vtask_id == 0:
                            # Modular: loss at position 1
                            vloss = F.cross_entropy(
                                vlogits[:, 1, :], vmod_target.to(DEVICE)
                            )
                            vacc = (
                                vlogits[:, 1, :].argmax(-1)
                                == vmod_target.to(DEVICE)
                            ).float().mean()
                            mod_losses.append(vloss.item())
                            mod_accs.append(vacc.item())
                        else:
                            # Induction: standard LM loss
                            vloss = F.cross_entropy(
                                vlogits.view(-1, vlogits.size(-1)), vy.view(-1)
                            )
                            vacc = (vlogits.argmax(-1) == vy).float().mean()
                            ind_losses.append(vloss.item())
                            ind_accs.append(vacc.item())

                    _mod_loss = float(np.mean(mod_losses)) if mod_losses else float("nan")
                    _mod_acc = float(np.mean(mod_accs)) if mod_accs else float("nan")
                    _ind_loss = float(np.mean(ind_losses)) if ind_losses else float("nan")
                    _ind_acc = float(np.mean(ind_accs)) if ind_accs else float("nan")
                    _all_losses = mod_losses + ind_losses
                    _all_accs = mod_accs + ind_accs
                    logger.info(
                        f"Step {step}: Val Loss = {np.mean(_all_losses):.4f}, "
                        f"Val Acc = {np.mean(_all_accs):.4f} "
                        f"(mod loss {_mod_loss:.4f} acc {_mod_acc:.4f} | "
                        f"ind loss {_ind_loss:.4f} acc {_ind_acc:.4f})"
                    )
                    # Log validation metrics to W&B
                    if wandb_run and log_wandb_metrics:
                        log_wandb_metrics(wandb_run, {
                            f"seed_{seed}/val_loss": float(np.mean(_all_losses)),
                            f"seed_{seed}/val_acc": float(np.mean(_all_accs)),
                            f"seed_{seed}/val_modular_loss": _mod_loss,
                            f"seed_{seed}/val_modular_acc": _mod_acc,
                            f"seed_{seed}/val_induction_loss": _ind_loss,
                            f"seed_{seed}/val_induction_acc": _ind_acc,
                        }, step=step)
                model.train()

    pbar.close()

    # Final evaluation
    model.eval()
    with torch.no_grad():
        # Modular addition eval - use the padded data format
        _final_offset = int(cfg["task"]["modular"].get("vocab_offset", 0))
        mod_train, mod_val = make_modular_addition_data(
            cfg["task"]["modular"]["modulus"],
            cfg["task"]["modular"]["train_fraction"],
            seq_len=cfg["task"]["induction"]["seq_len"],
            seed=seed,
            vocab_offset=_final_offset,
        )
        mod_val_loader = DataLoader(mod_val, batch_size=train_cfg["batch_size"])

        mod_correct = 0
        mod_total = 0
        for x, y, mod_target in mod_val_loader:
            x = x.to(DEVICE)
            mod_target = mod_target.to(DEVICE)
            logits, _ = model(x)
            pred = logits[:, 1, :].argmax(-1)  # Predict at position 1
            mod_correct += (pred == mod_target).sum().item()
            mod_total += mod_target.numel()
        mod_acc = mod_correct / mod_total if mod_total > 0 else 0.0

        # Induction eval
        ind_train, ind_val = make_repeated_token_data(
            vocab_size=cfg["task"]["induction"]["vocab_size"],
            seq_len=cfg["task"]["induction"]["seq_len"],
            num_train=cfg["task"]["induction"]["num_train"],
            num_val=cfg["task"]["induction"]["num_val"],
            prefix_ratio=cfg["task"]["induction"]["prefix_ratio"],
            seed=seed + 1000,
        )
        ind_val_loader = DataLoader(ind_val, batch_size=train_cfg["batch_size"])

        ind_correct = 0
        ind_total = 0
        for x, y in ind_val_loader:
            x = x.to(DEVICE)
            y = y.to(DEVICE)
            logits, _ = model(x)
            pred = logits.argmax(-1)
            ind_correct += (pred == y).sum().item()
            ind_total += y.numel()
        ind_acc = ind_correct / ind_total if ind_total > 0 else 0.0

        # Final Fourier analysis
        _final_P = cfg["task"]["modular"]["modulus"]
        mod_embeddings = model.embed.weight[
            _final_offset : _final_offset + _final_P
        ]
        fourier_result = fourier_decomposition(
            mod_embeddings, cfg["task"]["modular"]["modulus"]
        )
        sparsity = analyze_neuron_fourier_energy(
            fourier_result["fourier_magnitudes"], cfg["task"]["modular"]["modulus"]
        )
        # The post-audit energy metric, alongside the historical L1 reading.
        # The 2026-10-08 audit falsified the L1-mass k_99 (noise spread over
        # every bin calls a sparse embedding dense) and the 2026-10-14 P=113
        # reversal proved it on the real embeddings. A capstone run carrying
        # only the L1 reading cannot establish its Fourier regime — which is
        # exactly the caveat the 3x20k run had to carry. Both metrics now
        # land in the manifest; the energy one is the criterion.
        energy = fourier_energy_sparsity(
            mod_embeddings.detach().cpu(), cfg["task"]["modular"]["modulus"]
        )

        # Final K-composition (pure induction loader: 2-tuple batches)
        kcomp_scores = compute_k_composition_scores(
            model, ind_val_loader, num_batches=10
        )
        _head_scores = [
            v
            for k, v in kcomp_scores.items()
            if not k.startswith("_") and isinstance(v, (int, float))
        ]
        if kcomp_scores.get("_vacuous"):
            logger.warning("Final K-comp vacuous — not a measurement.")
            max_kcomp = 0.0
        else:
            max_kcomp = max(_head_scores) if _head_scores else 0.0

        # Log final evaluation metrics to W&B
        if wandb_run and log_wandb_metrics:
            log_wandb_metrics(wandb_run, {
                f"seed_{seed}/final_modular_acc": mod_acc,
                f"seed_{seed}/final_induction_acc": ind_acc,
                f"seed_{seed}/final_k_90": sparsity["k_90_mean"],
                f"seed_{seed}/final_k_99": sparsity["k_99_mean"],
                f"seed_{seed}/final_max_kcomp": max_kcomp,
            }, step=train_cfg["steps"])

    # Return metrics for aggregation
    return {
        "final_modular_acc": mod_acc,
        "final_induction_acc": ind_acc,
        "final_k_90": sparsity["k_90_mean"],
        "final_k_99": sparsity["k_99_mean"],
        "final_max_kcomp": max_kcomp,
        "total_steps": train_cfg["steps"],
        "model_params": count_parameters(model),
        # Post-audit energy metric (exp2's), the criterion for the
        # sparse/dense verdict; the L1 k_99 above stays for continuity with
        # the historical record.
        "final_k_energy_90": float(energy["k_energy_90"]),
        "final_frac_energy_top5": float(energy["frac_energy_top5"]),
        "final_energy_sparse": float(energy["is_sparse"]),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Capstone: Decoder-Only Transformer Training & Reverse-Engineering"
    )
    parser.add_argument(
        "--config", type=str, default="configs/capstone.yaml", help="Path to config YAML"
    )
    parser.add_argument(
        "--seed", type=int, default=42, help="Single seed (ignored if --seeds provided)"
    )
    parser.add_argument("--seeds", type=str, help="Comma-separated seeds, e.g. '0,1,2'")
    parser.add_argument(
        "--checkpoint-every",
        type=int,
        default=None,
        help="Checkpoint interval (default: config value; --quick sets 50)",
    )
    parser.add_argument(
        "--steps",
        type=int,
        default=None,
        help="Training steps override (default: config value; shakedowns set 2000)",
    )
    parser.add_argument(
        "--warmup-steps",
        type=int,
        default=None,
        help="Warmup steps override (default: config value; 2k shakedowns set 100)",
    )
    parser.add_argument("--save-model", action="store_true", help="Save final model checkpoints")
    parser.add_argument("--resume", type=int, default=0, help="Resume from step")
    parser.add_argument("--wandb", action="store_true", help="Log to Weights & Biases")
    parser.add_argument("--wandb-project", type=str, help="W&B project name")
    parser.add_argument("--wandb-entity", type=str, help="W&B entity/username")
    parser.add_argument("--quick", action="store_true", help="Quick mode for testing")
    parser.add_argument(
        "--vocab-offset",
        type=int,
        default=None,
        help=(
            "Dedicated id range for modular tokens (retune Arm A). "
            "0 or omitted = frozen control (0..P-1). Use >= induction "
            "vocab_size for a collision-free range."
        ),
    )
    parser.add_argument(
        "--modular-weight",
        type=float,
        default=None,
        help="Curriculum override for modular loss scaling (retune Arm B).",
    )
    parser.add_argument(
        "--induction-weight",
        type=float,
        default=None,
        help="Curriculum override for induction loss scaling (retune Arm B).",
    )
    parser.add_argument(
        "--weight-decay", type=float, default=None,
        help="AdamW weight decay override (ADR-0050; default: config value).",
    )
    parser.add_argument(
        "--manifest-path",
        type=str,
        default=None,
        help=(
            "Override the manifest path (default: "
            "results/<manifest_name from config>). Probes and shakedowns "
            "MUST set this so they can never overwrite the flagship manifest."
        ),
    )
    return parser


def resolve_manifest_path(
    manifest_override: str | None, cfg: dict[str, Any], quick: bool = False
) -> Path:
    """Resolve the manifest path without touching the flagship by accident.

    Shakedowns and probes MUST pass --manifest-path; the flagship path is
    only used when the override is None. Extracted so the contract is
    unit-testable without running training.

    `--quick` is a reduced config, not the canonical run, so it lands in
    `results/probe_exp6_capstone_quick.json` instead. This mirrors
    `src.results.resolve_manifest_path`, which exists because a `--quick` run
    once overwrote `results/exp6_capstone.json` in place and replaced the
    tracked run's git sha, device and interpreter versions with its own while
    RESULTS.md still cited that file as the record.
    """
    if manifest_override:
        return Path(manifest_override)
    if quick:
        return RESULTS_DIR / "probe_exp6_capstone_quick.json"
    return RESULTS_DIR / str(cfg["output"]["manifest_name"])


def main() -> None:
    args = build_parser().parse_args()

    # Load config
    with open(args.config) as fh:
        cfg = yaml.safe_load(fh)

    # Quick mode overrides
    if args.quick:
        cfg["training"]["steps"] = 100
        cfg["training"]["batch_size"] = 32
        cfg["model"]["d_model"] = 64
        cfg["model"]["n_layers"] = 2
        cfg["model"]["n_heads"] = 4
        cfg["model"]["d_mlp"] = 256
        cfg["task"]["induction"]["vocab_size"] = 256
        cfg["task"]["induction"]["seq_len"] = 32
        cfg["task"]["induction"]["num_train"] = 512
        cfg["task"]["induction"]["num_val"] = 128
        cfg["task"]["modular"]["modulus"] = 17
        cfg["checkpoint_every"] = 50
        logger.info("QUICK MODE: reduced config for fast iteration")

    # Override from CLI
    if args.seeds:
        seeds = parse_seeds(args.seeds)
    else:
        seeds = [args.seed]

    if args.checkpoint_every:
        cfg["checkpoint_every"] = args.checkpoint_every

    if args.steps:
        cfg["training"]["steps"] = args.steps

    if args.warmup_steps is not None:
        cfg["training"]["warmup_steps"] = args.warmup_steps

    if args.vocab_offset is not None:
        cfg["task"]["modular"]["vocab_offset"] = args.vocab_offset

    if args.modular_weight is not None:
        cfg["training"]["modular_weight"] = args.modular_weight

    if args.induction_weight is not None:
        cfg["training"]["induction_weight"] = args.induction_weight

    if args.weight_decay is not None:
        cfg["training"]["weight_decay"] = args.weight_decay

    # W&B setup
    wandb_run = None
    if args.wandb:
        try:
            import wandb

            wandb_run = wandb.init(
                project=args.wandb_project
                or cfg.get("wandb_project", "from-gradient-to-transformer-capstone"),
                entity=args.wandb_entity or cfg.get("wandb_entity"),
                config=cfg,
                tags=cfg.get("wandb_tags", ["capstone"]),
                group=f"seed-{seeds[0]}" if len(seeds) == 1 else "multi-seed",
            )
        except ImportError:
            logger.warning("wandb not installed, skipping W&B logging")

    # Import runner's W&B utilities for per-step logging
    from src.experiments.runner import log_wandb_artifact, log_wandb_metrics

    # Run multi-seed
    checkpoint_dir = CHECKPOINTS_DIR if args.save_model else None

    def seed_fn(seed: int) -> dict[str, float]:
        return train_single_seed(
            cfg,
            seed,
            resume_step=args.resume,
            checkpoint_dir=checkpoint_dir,
            wandb_run=wandb_run,
            log_wandb_metrics=log_wandb_metrics,
            log_wandb_artifact=log_wandb_artifact,
        )

    aggregate = run_seeds(seed_fn, seeds)

    # Save manifest
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    manifest = ResultsManifest.from_run(
        experiment="exp6_capstone",
        seeds=seeds,
        args=cfg,
        per_seed_metrics=aggregate.per_seed,
        aggregate=aggregate.aggregate,
        wall_clock_seconds=aggregate.wall_clock_seconds,
        device=str(DEVICE),
        n_parameters=(
            int(aggregate.per_seed[0]["model_params"])
            if aggregate.per_seed and "model_params" in aggregate.per_seed[0]
            else None
        ),
    )
    manifest_path = resolve_manifest_path(args.manifest_path, cfg, quick=args.quick)
    manifest.save(manifest_path)
    logger.info(f"Saved manifest to {manifest_path}")

    # Log to W&B
    if wandb_run:
        for metric, stats in aggregate.aggregate.items():
            wandb_run.summary[metric] = stats["mean"]
        wandb_run.finish()

    # Print summary
    logger.info("=== CAPSTONE TRAINING COMPLETE ===")
    for metric, stats in aggregate.aggregate.items():
        logger.info(f"  {metric}: {stats['mean']:.4f} ± {stats['std']:.4f} (n={int(stats['n'])})")


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s"
    )
    main()

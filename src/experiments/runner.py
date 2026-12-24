"""Multi-seed experiment runner.

Repeats a single-seed experiment function across several seeds and
aggregates the results into mean/std/min/max per metric. This module only
handles the looping and aggregation — actual seeding still goes through the
existing `src.reproducibility.set_seed`, called by each experiment's own
training routine exactly as it already is for single-seed runs.

Built 2026-08-02 (Micro-Phase 8, the Evidence Pass) because
`checklists/reproducibility-checklist.md` claimed
"[x] Results reported as mean ± std over ≥3 seeds" while no experiment in
`src/` had ever run more than one seed. See
vault/06_production_ai/notes/multi-seed-experiment-design.md.

Optional W&B integration added 2026-09-01 for experiment tracking.
"""

from __future__ import annotations

import logging
import time
from collections.abc import Callable, Collection, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from src.results import ResultsManifest, per_seed_manifest_path

logger = logging.getLogger(__name__)


# Optional W&B integration — lazy import to avoid hard dependency
_wandb: Any = None


def _get_wandb() -> Any:
    global _wandb
    if _wandb is None:
        try:
            import wandb

            _wandb = wandb
        except ImportError:
            _wandb = False
    return _wandb


def log_wandb_metrics(run: Any, metrics: dict[str, float], step: int | None = None) -> None:
    """Log metrics to W&B run if available."""
    wandb = _get_wandb()
    if not wandb or run is None:
        return
    try:
        if hasattr(run, "log"):
            run.log(metrics, step=step)
    except Exception as e:
        logger.warning(f"Failed to log metrics to W&B: {e}")


def log_wandb_artifact(run: Any, filepath: str, name: str, type_: str = "model") -> None:
    """Log file as W&B artifact if available."""
    wandb = _get_wandb()
    if not wandb or run is None:
        return
    try:
        if hasattr(run, "log_artifact"):
            artifact = wandb.Artifact(name, type=type_)
            artifact.add_file(filepath)
            run.log_artifact(artifact)
    except Exception as e:
        logger.warning(f"Failed to log artifact to W&B: {e}")


@dataclass
class SeedAggregate:
    """Per-metric mean/std/min/max/n aggregated across seeds, plus the raw
    per-seed values (never discard the individual runs — the aggregate is a
    summary, not the source of truth)."""

    per_seed: list[dict[str, float]]
    aggregate: dict[str, dict[str, float]]
    wall_clock_seconds: float

    def summary_line(self, metric: str, fmt: str = ".4f") -> str:
        a = self.aggregate[metric]
        return (
            f"{a['mean']:{fmt}} ± {a['std']:{fmt}} "
            f"(n={int(a['n'])}, range [{a['min']:{fmt}}, {a['max']:{fmt}}])"
        )


def run_seeds(
    fn: Callable[[int], dict[str, float]],
    seeds: Sequence[int],
    *,
    optional_keys: Collection[str] = (),
    on_seed: Callable[[int, dict[str, float], float], None] | None = None,
) -> SeedAggregate:
    """Run `fn(seed)` once per seed and aggregate the returned metric dicts.

    `fn` is responsible for calling `src.reproducibility.set_seed(seed)`
    itself — exactly what every experiment's training routine already does
    for a single seed — and must return a flat `dict[str, float]` of scalar
    metrics. Every seed must report the same *required* metric keys; a seed
    run that silently drops one produces a silently smaller aggregate, which
    is worse than a loud failure.

    ``optional_keys`` names the metrics whose measurement can be undefined
    for a seed (for instance an ablation drop when no head was confirmed).
    Those keys may be absent from individual seeds; they enter the aggregate
    only when every seed carries them, and the per-seed values remain the
    source of truth. A key outside ``optional_keys`` that a seed drops is
    still an error.

    ``on_seed`` is called with ``(seed, metrics, wall_clock_seconds)`` as
    soon as that seed finishes, *before* the next one starts. A long run uses
    it to write a per-seed manifest, so a session that dies before the last
    seed still leaves the completed seeds recoverable. An exception from
    ``on_seed`` propagates: a broken recovery artifact is a bug, not a
    logging inconvenience.

    Raises:
        ValueError: if `seeds` is empty, or if seeds disagree on which
            required metric keys they report.
    """
    if not seeds:
        raise ValueError("run_seeds requires at least one seed")

    per_seed: list[dict[str, float]] = []
    start = time.monotonic()
    for seed in seeds:
        logger.info(f"=== seed {seed} ===")
        seed_start = time.monotonic()
        metrics = fn(seed)
        per_seed.append(metrics)
        if on_seed is not None:
            on_seed(seed, metrics, time.monotonic() - seed_start)
    wall_clock = time.monotonic() - start

    optional = set(optional_keys)
    first_keys = set(per_seed[0])
    required = first_keys - optional
    for i, m in enumerate(per_seed[1:], start=1):
        current = set(m)
        missing = required - current
        unexpected = (current - optional) - first_keys
        if missing or unexpected:
            raise ValueError(
                f"Seed {seeds[i]} reported different metric keys "
                f"({current}) than seed {seeds[0]} ({first_keys}) — every "
                "seed must report the same required metrics for a valid "
                "aggregate."
            )

    aggregate = aggregate_metrics(per_seed)

    return SeedAggregate(per_seed=per_seed, aggregate=aggregate, wall_clock_seconds=wall_clock)


def aggregate_metrics(per_seed: list[dict[str, float]]) -> dict[str, dict[str, float]]:
    """Aggregate per-seed metric dicts into mean/std/min/max/n per metric.

    The single aggregation used by the live runner and by the manifest
    producers that rebuild manifests from disk checkpoints, so a pinned
    manifest is indistinguishable from a locally-run one. Only metrics
    present in *every* seed are aggregated: an optional measurement that one
    seed did not take has no run-level mean, and inventing one would be the
    fabrication this module exists to prevent."""
    if not per_seed:
        raise ValueError("aggregate_metrics requires at least one seed")
    keys = set(per_seed[0])
    for m in per_seed[1:]:
        keys &= set(m)
    aggregate: dict[str, dict[str, float]] = {}
    for key in keys:
        values = np.array([m[key] for m in per_seed], dtype=float)
        aggregate[key] = {
            "mean": float(values.mean()),
            "std": float(values.std(ddof=0)) if len(values) > 1 else 0.0,
            "min": float(values.min()),
            "max": float(values.max()),
            "n": float(len(values)),
        }
    return aggregate


def write_seed_manifest(
    experiment: str,
    base_path: Path,
    seed: int,
    args: dict[str, Any],
    metrics: dict[str, float],
    wall_clock_seconds: float,
    device: str,
    n_parameters: int,
    source_provenance: dict[str, Any] | None = None,
) -> Path:
    """Write the per-seed recovery manifest of a multi-seed run next to `base_path`.

    The multi-seed manifest is the record; this file exists so a session that
    dies at seed 2 still leaves seeds 0 and 1 recoverable.
    """
    manifest_path = per_seed_manifest_path(base_path, seed)
    manifest = ResultsManifest.from_run(
        experiment=experiment,
        seeds=[seed],
        args=args,
        per_seed_metrics=[metrics],
        aggregate=aggregate_metrics([metrics]),
        wall_clock_seconds=wall_clock_seconds,
        device=device,
        n_parameters=n_parameters,
        notes=(
            "One seed of a multi-seed run, written when the seed finished "
            "(recovery artifact; the multi-seed manifest is the record)."
        ),
    )
    if source_provenance:
        manifest.source_provenance = source_provenance
    manifest.save(manifest_path)
    logger.info(f"Saved seed {seed} recovery manifest to {manifest_path}")
    return manifest_path


def parse_seeds(seeds_arg: str) -> list[int]:
    """Parse a comma-separated `--seeds` CLI argument, e.g. "0,1,2"."""
    return [int(s.strip()) for s in seeds_arg.split(",") if s.strip()]

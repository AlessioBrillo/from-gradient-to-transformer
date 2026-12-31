"""Rung 1b: what decides which circuit copies, and what makes it drift? (ADR-0056 to ADR-0058)

The models, the measures and the verdicts were fixed in the three ADRs before this code was written.
Training needs a GPU, measuring does not:

    python -m src.experiments.exp16_circuit_origin train grid   # 12 weights x 10 data streams
    python -m src.experiments.exp16_circuit_origin train twins  # the census without weight decay
    python -m src.experiments.exp16_circuit_origin train branch-decay  # 28 models of the grid, on
    python -m src.experiments.exp16_circuit_origin train branch-none   # from epoch 250
    python -m src.experiments.exp16_circuit_origin fetch grid   # the published weights
    python -m src.experiments.exp16_circuit_origin measure grid
    python -m src.experiments.exp16_circuit_origin measure twins
    python -m src.experiments.exp16_circuit_origin measure branch

Measuring writes each model down as it goes: if it is stopped, the same command continues.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import logging
import math
import time
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any

import numpy as np
import torch

from src.experiments.exp13_copy_channels import split_logits
from src.experiments.exp14_circuit_census import (
    BATCH,
    COPIES,
    EPOCHS,
    FIRST_SEED,
    GATE_ERROR,
    SMALL,
    SNAPSHOTS,
    STEPS_PER_EPOCH,
    WEIGHTS,
    Instrument,
    State,
    fetch,
    known_models_gate,
    model_from,
    projected_hours,
    sample_tokens,
    train,
)
from src.experiments.runner import aggregate_metrics
from src.results import ResultsManifest, count_parameters, git_provenance

logger = logging.getLogger(__name__)

# --- Frozen by ADR-0056 ------------------------------------------------------------------
INITS, STREAMS = tuple(range(200, 212)), tuple(range(300, 310))
STOP, GRID_SNAPSHOTS, GRID_DATA_SEED = 250, (50, 100, 150, 250), 1056
MAX_HOURS, FREE, BLUR = 8.0, 0.5, (0.1, 0.9)
MIN_COPYING, MAX_BLURRED, SHARE_RANGE = 114, 6, (0.05, 0.95)
PERMUTATIONS, P_GRID = 10_000, 0.025
# --- Frozen by ADR-0057 ------------------------------------------------------------------
TWINS = tuple(range(FIRST_SEED, FIRST_SEED + SMALL))
EARLY, DRIFT, MIN_PAIRS, P_TWINS = 250, 0.2, 25, 0.05
# --- Frozen by ADR-0058 ------------------------------------------------------------------
BRANCH_SEED, BRANCH_SNAPSHOTS = 1058, (250, 300, 500, 1000, 2000, 3000)
MIN_BRANCH_PAIRS, MIN_DRIFTING, P_BRANCH = 24, 6, 0.05
BRANCH_DECAY = {"branch-decay": 0.1, "branch-none": 0.0}
# -----------------------------------------------------------------------------------------
CKPT = {k: Path(f"checkpoints/circuit_{k.replace('-', '_')}.pt")
        for k in ("grid", "twins", "branch-decay", "branch-none")}
RELEASES = "https://github.com/AlessioBrillo/from-gradient-to-transformer/releases/download/"
URL = {k: f"{RELEASES}{tag}/" for k, tag in (("grid", "v5.0.0"), ("twins", "v5.0.0"),
                                             ("branch-decay", "v5.1.0"),
                                             ("branch-none", "v5.1.0"))}
SHA256 = {"grid": "2dbf01c51b13685d69ee96d1f8dc830dd9b4383b5fa323efbfa420876376f8d2",
          "twins": "04cb99bffc93794cfdc7696b0732f04407b5755e06d038d9be6880205ca4080b",
          "branch-decay": "34b7ddc72ef583ff97161be505ec9a765d02a6dbbdcbb8466dd24d44def26040",
          "branch-none": "4b91d46645eafce1dd2b0cce8355b36c88429c40d54eb8b29d12317186ff875e"}
# ADR-0059: marked dirty only by the logs of their own run, and repeated by a clean one.
ACCEPTED_DIRTY = frozenset({"34b7ddc72ef583ff97161be505ec9a765d02a6dbbdcbb8466dd24d44def26040",
                            "4b91d46645eafce1dd2b0cce8355b36c88429c40d54eb8b29d12317186ff875e"})
OUT = {"grid": Path("results/circuit_origin.json"), "twins": Path("results/circuit_drift.json"),
       "branch": Path("results/circuit_settled.json")}


def grid_batches(device: torch.device, streams: tuple[int, ...], per_stream: int,
                 batch: int = BATCH) -> Callable[[], torch.Tensor]:
    """A source of batches where the `per_stream` models of one stream see the same tokens."""
    generators = [torch.Generator(device).manual_seed(s) for s in streams]

    def draw() -> torch.Tensor:
        tokens = torch.stack([sample_tokens(batch, g, device) for g in generators])
        return tokens.repeat_interleave(per_stream, dim=0)

    return draw


def permutation_p(outcomes: np.ndarray, axis: int, n: int = PERMUTATIONS) -> float:
    """Do the rows (`axis` 1: average over columns) differ more than chance? NaN: no model."""
    rng, present = np.random.default_rng(0), ~np.isnan(outcomes)
    values = outcomes[present]

    def spread(cells: np.ndarray) -> float:
        grid = np.full(outcomes.shape, np.nan)
        grid[present] = cells
        return float(np.nanvar(np.nanmean(grid, axis=axis)))

    observed = spread(values)
    extreme = sum(spread(rng.permutation(values)) >= observed - 1e-12 for _ in range(n))
    return (1 + extreme) / (n + 1)


def explained(outcomes: np.ndarray) -> tuple[float, float]:
    """Share of the variance of the outcomes due to rows and to columns (two-way random effects)."""
    grand = np.nanmean(outcomes)
    rows = np.nanmean(outcomes, axis=1, keepdims=True)
    cols = np.nanmean(outcomes, axis=0, keepdims=True)
    additive = rows + cols - grand
    y = np.where(np.isnan(outcomes), additive, outcomes)  # a missing cell adds no residual
    r, c = y.shape
    residual = float(((y - additive) ** 2).sum()) / ((r - 1) * (c - 1))
    by_row = max(0.0, (c * float(((rows - grand) ** 2).sum()) / (r - 1) - residual) / c)
    by_col = max(0.0, (r * float(((cols - grand) ** 2).sum()) / (c - 1) - residual) / r)
    total = by_row + by_col + residual
    return (by_row / total, by_col / total) if total > 0 else (0.0, 0.0)


def explained_interval(outcomes: np.ndarray, n: int = 2000) -> np.ndarray:
    """95% interval of both shares, resampling rows and columns: `[[low, high], [low, high]]`."""
    rng, (r, c) = np.random.default_rng(1), outcomes.shape
    draws = [explained(outcomes[rng.integers(0, r, r)][:, rng.integers(0, c, c)]) for _ in range(n)]
    interval: np.ndarray = np.quantile(np.array(draws), [0.025, 0.975], axis=0).T
    return interval


def sign_test(only_first: int, only_second: int) -> float:
    """Two-sided exact p-value of a split of the discordant pairs."""
    n, k = only_first + only_second, max(only_first, only_second)
    return float(min(1.0, 2 * sum(math.comb(n, i) for i in range(k, n + 1)) / 2**n))


def flip_test(differences: list[float]) -> float:
    """Two-sided exact p-value of the sum when the sign of each difference is arbitrary."""
    signs = np.array(list(itertools.product((1, -1), repeat=len(differences))))
    return float((np.abs(signs @ np.array(differences)) >= abs(sum(differences)) - 1e-12).mean())


def branch_points(cells: list[dict[str, float]]) -> list[int]:
    """The grid models to continue: per initialization two that do without the value, one not."""
    chosen = []
    for init in INITS:
        mine = sorted((c["data_seed"], i) for i, c in enumerate(cells) if c["init_seed"] == init)
        for family, n in ((1.0, 2), (0.0, 1)):
            chosen += [i for _, i in mine if cells[i]["value_free"] == family][:n]
    return chosen


def grid_problem(copying: int, free: np.ndarray) -> str | None:
    """Why the grid gives no verdict, or None. `free`: accuracies without the value."""
    blurred = int(((free > BLUR[0]) & (free < BLUR[1])).sum())
    share = float((free >= FREE).mean()) if len(free) else 0.0
    if copying < MIN_COPYING:
        return f"only {copying} models copy"
    if blurred > MAX_BLURRED:
        return f"{blurred} models are in neither family"
    if not SHARE_RANGE[0] <= share <= SHARE_RANGE[1]:
        return f"the share of value-free models is {share:.2f}"
    return None


def accuracy_with(instrument: Instrument, state: State, index: int, keep: str) -> float:
    with torch.no_grad():
        return instrument._accuracy(split_logits(model_from(state, index), instrument.x, keep))


def load_known_gate(instrument: Instrument) -> dict[str, Any]:
    """Check the instrument on the six known models; return the published census."""
    weights: dict[str, Any] = torch.load(WEIGHTS, map_location="cpu", weights_only=True)
    known_models_gate(instrument, weights["known"])
    census: dict[str, Any] = weights["census"]
    return census


def load_run(path: Path) -> dict[str, Any]:
    run: dict[str, Any] = torch.load(path, map_location="cpu", weights_only=True)
    if run["git_dirty"] and hashlib.sha256(path.read_bytes()).hexdigest() not in ACCEPTED_DIRTY:
        raise SystemExit("the models were trained on a dirty tree: no verdict")
    return run


def in_pieces(
    kinds: Iterable[str], n: int, measure_one: Callable[[int], dict[str, float]]
) -> tuple[list[dict[str, float]], float]:
    """The rows of `n` models, and the seconds spent on those measured before this process.

    Finished rows are kept beside the weights, under the hash of the weights and the commit, so
    rows of other weights or other code are never joined. A dirty tree keeps nothing.
    """
    sha, dirty = git_provenance()
    files = [CKPT[k] for k in kinds]
    weights = hashlib.sha256(b"".join(f.read_bytes() for f in files)).hexdigest()[:12]
    kept = files[0].with_suffix(f".{weights}.{sha}.jsonl")
    lines = kept.read_text().splitlines(keepends=True) if kept.is_file() and not dirty else []
    done = [json.loads(line) for line in lines if line.endswith("\n")]  # not a half-written one
    earlier = sum(d["seconds"] for d in done)
    if not dirty:
        kept.write_text("".join(line for line in lines if line.endswith("\n")))
    for i in range(len(done), n):
        start = time.monotonic()
        done.append({"row": measure_one(i), "seconds": time.monotonic() - start})
        if not dirty:
            with kept.open("a") as file:
                file.write(json.dumps(done[-1]) + "\n")
    return [d["row"] for d in done], earlier


def save(kind: str, seeds: list[int], rows: list[dict[str, float]], run: dict[str, Any],
         args: dict[str, Any], start: float, notes: str) -> None:
    logger.info(notes)
    ResultsManifest.from_run(
        experiment=OUT[kind].stem, seeds=seeds,
        args={**args, "epochs": run["epochs"], "weight_decay": run["weight_decay"],
              "train_git_sha": run["git_sha"], "train_device": run["device"],
              "train_torch": run["torch"], "train_seconds": run["seconds"]},
        per_seed_metrics=rows, aggregate=aggregate_metrics(rows),
        wall_clock_seconds=time.monotonic() - start, device="cpu",
        n_parameters=count_parameters(model_from(next(iter(run["states"].values())), 0)),
        notes=notes,
    ).save(OUT[kind])


def measure_grid() -> int:
    start, instrument = time.monotonic(), Instrument(data_seed=GRID_DATA_SEED)
    load_known_gate(Instrument())
    run = load_run(CKPT["grid"])

    def measure_one(i: int) -> dict[str, float]:
        intact, error = instrument.intact(model_from(run["states"][STOP], i))
        if error > GATE_ERROR:
            raise SystemExit("instrument gate failed: the split forward pass is not the model")
        row = {"init_seed": float(run["seeds"][i]), "data_seed": float(run["streams"][i]),
               "gate_max_error": error, "copy_accuracy": intact, "copies": float(intact >= COPIES)}
        for e in GRID_SNAPSHOTS:
            row[f"keep_QK_at_{e}"] = accuracy_with(instrument, run["states"][e], i, "QK")
            row[f"copy_accuracy_at_{e}"] = accuracy_with(instrument, run["states"][e], i, "QKVD")
        row["value_free"] = float(row[f"keep_QK_at_{STOP}"] >= FREE)
        logger.info(f"{i + 1}: init {run['seeds'][i]}, data {run['streams'][i]}, "
                    f"without the value {row[f'keep_QK_at_{STOP}']:.2f}")
        return row

    rows, earlier = in_pieces(["grid"], len(INITS) * len(STREAMS), measure_one)
    copying = [r for r in rows if r["copies"]]
    problem = grid_problem(len(copying), np.array([r[f"keep_QK_at_{STOP}"] for r in copying]))
    if problem:
        raise SystemExit(f"no verdict: {problem}")
    cells = np.array([r["value_free"] if r["copies"] else np.nan for r in rows])
    outcomes = cells.reshape(len(STREAMS), len(INITS)).T  # rows: initial weights; columns: data
    p = [permutation_p(outcomes, axis) for axis in (1, 0)]
    shares, interval = explained(outcomes), explained_interval(outcomes)
    summary: dict[str, float] = {}
    for name, value, share, (low, high) in zip(("init", "data"), p, shares, interval):
        summary |= {f"p_{name}": value, f"{name}_matters_pass": float(value < P_GRID),
                    f"share_{name}": share, f"share_{name}_low": float(low),
                    f"share_{name}_high": float(high)}
    save("grid", [int(a * 1000 + b) for a, b in zip(run["seeds"], run["streams"])],
         [{**r, **summary} for r in rows], run,
         {"adr": "0056", "stopped_at": STOP, "data_seed": GRID_DATA_SEED}, start - earlier,
         f"{len(copying)} of {len(rows)} models copy, {np.nanmean(outcomes):.0%} value-free. "
         f"{ {k: round(v, 4) for k, v in summary.items()} }")
    return 0


def pair_row(instrument: Instrument, decay: dict[str, Any], none: dict[str, Any],
             i: int) -> dict[str, float]:
    """Model `i` with and without weight decay: how far its circuit moves after epoch 250."""
    row: dict[str, float] = {}
    for arm, run in (("decay", decay), ("none", none)):
        for e in (EARLY, EPOCHS):
            intact, error = instrument.intact(model_from(run["states"][e], i))
            if error > GATE_ERROR:
                raise SystemExit("instrument gate failed: the split pass is not the model")
            row[f"{arm}_copy_accuracy_at_{e}"] = intact
            for keep in ("KV", "QK"):
                row[f"{arm}_keep_{keep}_at_{e}"] = accuracy_with(
                    instrument, run["states"][e], i, keep)
            row[f"{arm}_weight_norm_at_{e}"] = math.sqrt(
                sum(float(v[i].pow(2).sum()) for v in run["states"][e].values()))
        before, after = (row[f"{arm}_keep_KV_at_{e}"] for e in (EARLY, EPOCHS))
        row[f"{arm}_fall"] = before - after
        row[f"{arm}_drifts"] = float(row[f"{arm}_fall"] >= DRIFT)
        row[f"{arm}_old_rule_confirms"] = float(
            instrument.old_rule(model_from(run["states"][EPOCHS], i)))
    row["counts"] = float(all(row[f"{a}_copy_accuracy_at_{e}"] >= COPIES
                              for a in ("decay", "none") for e in (EARLY, EPOCHS)))
    logger.info(f"model {i}: fall {row['decay_fall']:.2f} with decay, "
                f"{row['none_fall']:.2f} without")
    return row


def measure_twins() -> int:
    start, instrument = time.monotonic(), Instrument()
    census, twins = load_known_gate(instrument), load_run(CKPT["twins"])
    if list(census["seeds"]) != list(twins["seeds"]):
        raise SystemExit("the twins do not have the seeds of the census")

    def measure_one(i: int) -> dict[str, float]:
        row = pair_row(instrument, census, twins, i)
        row["same_family_early"] = float((row[f"decay_keep_QK_at_{EARLY}"] >= FREE)
                                         == (row[f"none_keep_QK_at_{EARLY}"] >= FREE))
        return row

    rows, earlier = in_pieces(["twins"], len(twins["seeds"]), measure_one)
    pairs = [r for r in rows if r["counts"]]
    if len(pairs) < MIN_PAIRS:
        raise SystemExit(f"no verdict: only {len(pairs)} pairs count")
    only_decay = sum(r["decay_drifts"] > r["none_drifts"] for r in pairs)
    only_none = sum(r["none_drifts"] > r["decay_drifts"] for r in pairs)
    p = sign_test(only_decay, only_none)
    summary = {"sign_test_p": p, "only_with_decay": float(only_decay),
               "only_without_decay": float(only_none),
               "decay_drives_drift_pass": float(p < P_TWINS and only_decay > only_none)}
    save("twins", list(twins["seeds"]), [{**r, **summary} for r in rows], twins,
         {"adr": "0057", "census_torch": census["torch"], "census_git_sha": census["git_sha"]},
         start - earlier, f"{len(pairs)} pairs count. {summary}")
    return 0


def measure_branch() -> int:
    start, instrument = time.monotonic(), Instrument(data_seed=BRANCH_SEED)
    load_known_gate(Instrument())
    decay, none, grid = (load_run(CKPT[k]) for k in ("branch-decay", "branch-none", "grid"))
    for name, w in grid["states"][STOP].items():
        for run in (decay, none):
            if not torch.equal(run["states"][EARLY][name], w[run["grid_index"]]):
                raise SystemExit("the arms do not start from the weights of the grid")

    def measure_one(i: int) -> dict[str, float]:
        row = {"init_seed": float(decay["seeds"][i]), "data_seed": float(decay["streams"][i]),
               **pair_row(instrument, decay, none, i)}
        row["value_free"] = float(row[f"decay_keep_QK_at_{EARLY}"] >= FREE)
        for e in BRANCH_SNAPSHOTS[1:-1]:
            for arm, run in (("decay", decay), ("none", none)):
                for keep in ("KV", "QK"):
                    row[f"{arm}_keep_{keep}_at_{e}"] = accuracy_with(
                        instrument, run["states"][e], i, keep)
        return row

    rows, earlier = in_pieces(["branch-decay", "branch-none"], len(decay["seeds"]), measure_one)
    pairs = [r for r in rows if r["counts"]]
    drifting = [sum(r[f"{arm}_drifts"] for r in pairs) for arm in ("decay", "none")]
    if len(pairs) < MIN_BRANCH_PAIRS or drifting[0] < MIN_DRIFTING:
        raise SystemExit(f"no verdict: {len(pairs)} pairs count, {drifting[0]:.0f} drift")
    differences = [sum(r["decay_drifts"] - r["none_drifts"] for r in pairs if r["init_seed"] == s)
                   for s in INITS]
    p = flip_test(differences)
    summary = {"flip_test_p": p, "drift_with_decay": drifting[0], "drift_without": drifting[1],
               "decay_moves_settled_pass": float(p < P_BRANCH and sum(differences) > 0)}
    save("branch", [int(r["init_seed"] * 1000 + r["data_seed"]) for r in rows],
         [{**r, **summary} for r in rows], decay,
         {"adr": "0058", "data_seed": BRANCH_SEED,
          "train_git_dirty": decay["git_dirty"], "weight_decay_none": none["weight_decay"],
          "none_git_sha": none["git_sha"], "none_torch": none["torch"],
          "none_seconds": none["seconds"]}, start - earlier,
         f"{len(pairs)} pairs count. {summary}")
    return 0


def continue_grid(kind: str, device: torch.device, steps_per_epoch: int = STEPS_PER_EPOCH) -> None:
    """Continue the chosen models of the grid from epoch 250, with the weight decay of `kind`."""
    grid = load_run(CKPT["grid"])
    record = json.loads(OUT["grid"].read_text(encoding="utf-8"))
    chosen, generator = branch_points(record["per_seed_metrics"]), torch.Generator(device)
    generator.manual_seed(BRANCH_SEED)

    def draw() -> torch.Tensor:
        return sample_tokens(len(chosen) * BATCH, generator, device).view(len(chosen), BATCH, -1)

    train([grid["seeds"][i] for i in chosen], EPOCHS, BRANCH_SNAPSHOTS, device, CKPT[kind],
          steps_per_epoch, weight_decay=BRANCH_DECAY[kind], draw=draw, begin=STOP,
          start_from={k: v[chosen] for k, v in grid["states"][STOP].items()},
          extra={"streams": [grid["streams"][i] for i in chosen], "grid_index": chosen})


def train_on_gpu(kind: str) -> int:
    if not torch.cuda.is_available():
        raise SystemExit("training needs a GPU: see docs/agents/gpu-runs.md")
    device = torch.device("cuda")
    if kind == "twins":
        train(list(TWINS), EPOCHS, SNAPSHOTS, device, CKPT[kind], weight_decay=0.0)
        return 0
    if kind in BRANCH_DECAY:
        fetch(URL["grid"] + CKPT["grid"].name, CKPT["grid"], SHA256["grid"])
        continue_grid(kind, device)
        return 0
    n = len(INITS) * len(STREAMS)
    hours = projected_hours(n, device) * STOP / EPOCHS
    logger.info(f"{n} models to epoch {STOP}: {hours:.1f} h projected")
    if hours > MAX_HOURS:
        raise SystemExit("too slow for the budget of ADR-0056: reconsider the design")
    train(list(INITS) * len(STREAMS), EPOCHS, GRID_SNAPSHOTS, device, CKPT[kind], stop=STOP,
          draw=grid_batches(device, STREAMS, len(INITS)),
          extra={"streams": [s for s in STREAMS for _ in INITS]})
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["train", "fetch", "measure"])
    parser.add_argument("kind", choices=["grid", "twins", "branch", *BRANCH_DECAY])
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(message)s")
    if args.kind not in (OUT if args.command == "measure" else CKPT):
        parser.error(f"{args.command} does not take {args.kind}")
    if args.command == "train":
        return train_on_gpu(args.kind)
    if args.command == "fetch":
        fetch(URL[args.kind] + CKPT[args.kind].name, CKPT[args.kind], SHA256[args.kind])
        return 0
    return {"grid": measure_grid, "twins": measure_twins, "branch": measure_branch}[args.kind]()


if __name__ == "__main__":
    raise SystemExit(main())

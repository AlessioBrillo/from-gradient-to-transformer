"""Rung 1b: how often does each circuit carry the content-based copy? (ADR-0052)

The models, the label, the gate and the three verdicts were fixed in the ADR before this code was
written. Training needs a GPU, measuring does not:

    python -m src.experiments.exp14_circuit_census fetch      # download the published weights
    python -m src.experiments.exp14_circuit_census measure    # label, judge, compare to the record

`train` makes `checkpoints/circuit_census.pt` on a GPU; `pack` joins it with the six known models of
the gate into the one file that is published.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import logging
import math
import time
import urllib.request
from collections import Counter
from collections.abc import Callable, Iterable
from itertools import combinations
from pathlib import Path
from typing import Any

import torch
from torch.func import functional_call, grad_and_value, stack_module_state, vmap

from src.experiments.exp13_copy_channels import CHANNELS, SPEC, split_logits
from src.experiments.induction_detection import detect_from_inputs
from src.experiments.induction_tasks import TASK_VARIABLE, make_task_batch
from src.experiments.runner import aggregate_metrics
from src.models.attention_only_transformer import AttentionOnlyTransformer
from src.reproducibility import set_seed
from src.results import ResultsManifest, count_parameters, git_provenance

logger = logging.getLogger(__name__)

# --- Frozen by ADR-0052 ------------------------------------------------------------------
FIRST_SEED, LARGE, SMALL = 100, 60, 30
SESSION_HOURS, SESSIONS = 8.0, 2
EPOCHS, STEPS_PER_EPOCH, BATCH, LR, WEIGHT_DECAY, CLIP = 3000, 128, 64, 1e-3, 0.1, 1.0
SNAPSHOTS = (250, 500, 1000, 2000, EPOCHS)
N_SEQUENCES, DATA_SEED = 1024, 1052
SUFFICIENT, COPIES, GATE_ERROR = 0.9, 0.95, 1e-4
MIN_LABELLED, MAX_TOP, MAX_OLD_RULE = 0.9, 0.9, 0.5
REMOTE = "results/remote/{}/output/repo/checkpoints/induction_content/exp1_checkpoint_seed{}.pt"
KNOWN = {  # (run, seed): the label stated in the ADR
    ("induction-content-v2", 0): "KV", ("induction-content-v2", 1): "KV",
    ("induction-content-v2", 2): "K", ("induction-content", 0): "Q",
    ("induction-content", 1): "KV", ("induction-content", 2): "KV",
}
# -----------------------------------------------------------------------------------------
TRAIN_DATA_SEED = 52
CKPT = Path("checkpoints/circuit_census.pt")
WEIGHTS = Path("checkpoints/census_weights.pt")
WEIGHTS_URL = ("https://github.com/AlessioBrillo/from-gradient-to-transformer/releases/download/"
               "v4.1.0/census_weights.pt")
WEIGHTS_SHA256 = "18d290f4eedba6edbd479f3429c128c23a2f4eff33aa67f3eb45600288e68fc1"
RECORD = Path("results/circuit_census.json")
SUBSETS = ["".join(c) for n in range(4) for c in combinations("QKV", n)]
LABELS = [s or "empty" for s in SUBSETS] + ["ambiguous", "none"]
State = dict[str, torch.Tensor]


def sample_tokens(n: int, generator: torch.Generator, device: torch.device) -> torch.Tensor:
    """`n` sequences with the distribution of `induction_tasks.make_variable_tokens`, vectorised."""
    key_len, blocks, size = SPEC.key_len, SPEC.copy_blocks, SPEC.copy_block_len

    def rand(*shape: int) -> torch.Tensor:
        return torch.rand(*shape, generator=generator, device=device)

    distinct = rand(n, SPEC.vocab_size).argsort(dim=1)
    key, filler = distinct[:, :key_len], distinct[:, key_len : key_len + SPEC.filler_total]
    tokens = torch.full((n, SPEC.seq_len), -1, dtype=torch.long, device=device)
    tokens[:, :key_len] = key
    cuts = (rand(n, SPEC.filler_total - 1).argsort(dim=1)[:, :blocks] + 1).sort(dim=1).values
    inside = torch.arange(size, device=device)
    earliest = torch.zeros(n, dtype=torch.long, device=device)
    for i in range(blocks):
        latest = key_len - (blocks - i) * size
        start = earliest + (rand(n) * (latest - earliest + 1)).long()
        position = key_len + cuts[:, i] + i * size
        tokens.scatter_(1, position[:, None] + inside, key.gather(1, start[:, None] + inside))
        earliest = start + size
    tokens[tokens < 0] = filler.reshape(-1)
    return tokens


def new_model(seed: int) -> AttentionOnlyTransformer:
    set_seed(seed)
    return AttentionOnlyTransformer(SPEC.vocab_size, 64, 2, 4, SPEC.seq_len)


class Group:
    """Several models trained at once, each as if it were alone."""

    def __init__(self, seeds: Iterable[int], epochs: int, device: torch.device,
                 weight_decay: float = WEIGHT_DECAY) -> None:
        models = [new_model(s) for s in seeds]
        self.size = len(models)
        stacked, _ = stack_module_state(models)
        self.params: State = {k: v.detach().clone().to(device) for k, v in stacked.items()}
        self.skeleton = copy.deepcopy(models[0]).to("meta")
        self.optimizer = torch.optim.AdamW(
            list(self.params.values()), lr=LR, weight_decay=weight_decay
        )
        self.schedule = torch.optim.lr_scheduler.CosineAnnealingLR(self.optimizer, T_max=epochs)

        def loss(params: State, x: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
            logits = functional_call(self.skeleton, params, (x,))[0]
            return torch.nn.functional.cross_entropy(logits.flatten(0, 1), y.flatten())

        self._gradients: Callable[..., Any] = vmap(grad_and_value(loss))

    def step(self, tokens: torch.Tensor) -> None:
        """One optimizer step on `(models, batch, length)` tokens."""
        grads, _ = self._gradients(self.params, tokens[..., :-1], tokens[..., 1:])
        norm = sum(g.flatten(1).pow(2).sum(1) for g in grads.values()).sqrt()
        scale = (CLIP / (norm + 1e-6)).clamp(max=1.0)
        for name, p in self.params.items():
            p.grad = grads[name] * scale.view(-1, *[1] * (p.dim() - 1))
        self.optimizer.step()

    def predictions(self, x: torch.Tensor) -> torch.Tensor:
        """The most likely next tokens, `(models, batch, length)`."""
        with torch.no_grad():
            out: torch.Tensor = vmap(
                lambda p: functional_call(self.skeleton, p, (x,))[0].argmax(-1)
            )(self.params)
        return out


def projected_hours(n_models: int, device: torch.device, steps: int = 300) -> float:
    """Hours the whole training of `n_models` would take, from a few steps. Reads speed only."""
    group, generator = Group(range(n_models), EPOCHS, device), torch.Generator(device)

    def run(n: int) -> float:
        start = time.monotonic()
        for _ in range(n):
            tokens = sample_tokens(n_models * BATCH, generator, device)
            group.step(tokens.view(n_models, BATCH, -1))
        float(next(iter(group.params.values())).sum())  # wait for the device
        return time.monotonic() - start

    run(20)
    return run(steps) / steps * EPOCHS * STEPS_PER_EPOCH / 3600


def census_size(hours: Callable[[int], float]) -> int:
    """How many models to train, by the speed rule of the ADR."""
    large = hours(LARGE)
    logger.info(f"{LARGE} models: {large:.1f} h projected")
    if large <= SESSION_HOURS:
        return LARGE
    small = hours(SMALL)
    logger.info(f"{SMALL} models: {small:.1f} h projected")
    if small <= SESSION_HOURS * SESSIONS:
        return SMALL
    raise SystemExit("too slow for the budget of ADR-0052: reconsider the design")


def train(seeds: list[int], epochs: int, snapshots: Iterable[int], device: torch.device,
          path: Path, steps_per_epoch: int = STEPS_PER_EPOCH, weight_decay: float = WEIGHT_DECAY,
          stop: int | None = None, draw: Callable[[], torch.Tensor] | None = None,
          extra: dict[str, Any] | None = None, start_from: State | None = None,
          begin: int = 0) -> None:
    """Train the group and save its weights at every snapshot, in one file.

    `stop` ends the run early without changing the learning-rate schedule. `draw` replaces the
    source of the batches: `(models, batch, length)` tokens for each step. `extra` is saved too.
    `start_from` continues saved weights from the end of epoch `begin`, with an empty optimizer.
    """
    sha, dirty = git_provenance()
    group = Group(seeds, epochs, device, weight_decay)
    if start_from is not None:
        for name, p in group.params.items():
            p.copy_(start_from[name])
    for _ in range(begin):
        group.schedule.step()
    generator = torch.Generator(device).manual_seed(TRAIN_DATA_SEED)
    probe = make_task_batch(SPEC, 128, DATA_SEED + 1)
    x = probe.tokens[:, :-1].to(device)
    rows, pos = (t.to(device) for t in torch.nonzero(probe.copy_mask[:, :-1], as_tuple=True))
    answers = probe.tokens.to(device)[rows, pos + 1]
    first_copy = torch.full((len(seeds),), -1, dtype=torch.long)
    saved: dict[int, State] = {}
    if begin:
        saved[begin] = {k: v.cpu().clone() for k, v in group.params.items()}
    start = time.monotonic()
    path.parent.mkdir(parents=True, exist_ok=True)
    if draw is None:
        def draw() -> torch.Tensor:
            tokens = sample_tokens(len(seeds) * BATCH, generator, device)
            return tokens.view(len(seeds), BATCH, -1)

    for epoch in range(begin + 1, (stop or epochs) + 1):
        for _ in range(steps_per_epoch):
            group.step(draw())
        group.schedule.step()
        if epoch % 10 == 0:
            accuracy = (group.predictions(x)[:, rows, pos] == answers).float().mean(1).cpu()
            first_copy[(accuracy >= COPIES) & (first_copy < 0)] = epoch
        if epoch in snapshots:
            saved[epoch] = {k: v.cpu().clone() for k, v in group.params.items()}
            torch.save({"seeds": seeds, "epochs": epochs, "states": saved,
                        "weight_decay": weight_decay, **(extra or {}),
                        "first_copy_epoch": first_copy.tolist(), "git_sha": sha,
                        "git_dirty": dirty, "device": str(device),
                        "torch": str(torch.__version__), "seconds": time.monotonic() - start}, path)
            logger.info(f"epoch {epoch}: {int((first_copy > 0).sum())} models copy, "
                        f"{(time.monotonic() - start) / 3600:.2f} h")


def smallest_sufficient(accuracy: dict[str, float]) -> str:
    """The smallest set of channels that is enough alone, `ambiguous` or `none`."""
    enough = [s for s in SUBSETS if accuracy[s] >= SUFFICIENT]
    if not enough:
        return "none"
    size = min(map(len, enough))
    smallest = [s for s in enough if len(s) == size]
    return (smallest[0] or "empty") if len(smallest) == 1 else "ambiguous"


class Instrument:
    """The fixed sequences of the ADR and what is measured on them."""

    def __init__(self, n_sequences: int = N_SEQUENCES, data_seed: int = DATA_SEED) -> None:
        batch = make_task_batch(SPEC, n_sequences, data_seed)
        self.x = batch.tokens[:, :-1]
        self.rows, self.pos = torch.nonzero(batch.copy_mask[:, :-1], as_tuple=True)
        self.answers = batch.tokens[self.rows, self.pos + 1]

    def _accuracy(self, logits: torch.Tensor) -> float:
        return float((logits[self.rows, self.pos].argmax(-1) == self.answers).double().mean())

    @torch.no_grad()
    def subsets(self, model: AttentionOnlyTransformer, resample: bool = False) -> dict[str, float]:
        return {s: self._accuracy(split_logits(model, self.x, s, resample)) for s in SUBSETS}

    @torch.no_grad()
    def intact(self, model: AttentionOnlyTransformer) -> tuple[float, float]:
        """(copy accuracy, largest error of the split forward pass)."""
        logits = model(self.x)[0]
        error = float((split_logits(model, self.x, CHANNELS) - logits).abs().max())
        return self._accuracy(logits), error

    def old_rule(self, model: AttentionOnlyTransformer) -> bool:
        """Does the per-head rule of ADR-0033 confirm a head?"""
        report, _ = detect_from_inputs(model, self.x, task=TASK_VARIABLE)
        return report.confirmed_count > 0


def wilson(k: int, n: int) -> tuple[float, float]:
    """95% interval of a share."""
    z = 1.959963984540054
    p, d = k / n, 1 + z * z / n
    centre, half = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (centre - half) / d, (centre + half) / d


def verdicts(labels: list[str], confirmed: list[bool]) -> dict[str, float]:
    """The three ADR-0052 verdicts, over the models that copy."""
    n = len(labels)
    single = [x for x in labels if x not in ("ambiguous", "none")]
    top = max(Counter(single).values(), default=n)
    return {
        "label_works_pass": float(len(single) / n >= MIN_LABELLED),
        "no_single_circuit_pass": float(wilson(top, n)[1] < MAX_TOP),
        "old_rule_misses_pass": float(wilson(sum(confirmed), n)[1] < MAX_OLD_RULE),
    }


def model_from(state: State, index: int | None = None) -> AttentionOnlyTransformer:
    model = AttentionOnlyTransformer(SPEC.vocab_size, 64, 2, 4, SPEC.seq_len)
    model.load_state_dict({k: v if index is None else v[index] for k, v in state.items()})
    return model.eval()


def pack(census: Path, out: Path) -> str:
    """Join the census and the six known models, weights only, and return the hash of the file."""
    # Our own training output: the one place that needs the unsafe loader.
    run = torch.load(census, map_location="cpu", weights_only=False)
    known = {f"{name}/{seed}": torch.load(REMOTE.format(name, seed), map_location="cpu",
                                          weights_only=False)["model"] for name, seed in KNOWN}
    torch.save({"census": {**run, "torch": str(run["torch"])}, "known": known}, out)
    return hashlib.sha256(out.read_bytes()).hexdigest()


def fetch(url: str, out: Path, sha256: str) -> None:
    """Download the published weights; a file with another hash is not kept."""
    if not out.is_file() or hashlib.sha256(out.read_bytes()).hexdigest() != sha256:
        with urllib.request.urlopen(url) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != sha256:
            raise SystemExit(f"{url} does not have the expected hash: not saved")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
    logger.info(f"{out}: hash as published")


def different_from_record(rows: list[dict[str, float]], record: Path) -> list[str]:
    """Metrics of a new measurement that differ from the published ones by more than 0.001."""
    published = json.loads(record.read_text(encoding="utf-8"))
    return [f"seed {seed}: {k} is {new[k]:.4f}, published {old[k]:.4f}"
            for seed, new, old in zip(published["seeds"], rows, published["per_seed_metrics"])
            for k in old if k != "gate_max_error" and abs(new[k] - old[k]) > 1e-3]


def known_models_gate(instrument: Instrument, known: dict[str, State]) -> None:
    """The label of the six known models must be the one written in the ADR."""
    for (run, seed), expected in KNOWN.items():
        model = model_from(known[f"{run}/{seed}"])
        got, error = smallest_sufficient(instrument.subsets(model)), instrument.intact(model)[1]
        logger.info(f"known {run} seed {seed}: {got}, split error {error:.1e}")
        if got != expected or error > GATE_ERROR:
            raise SystemExit(f"instrument gate failed on {run} seed {seed}: no verdict")


def measure_model(states: dict[int, State], index: int, last: int,
                  instrument: Instrument) -> dict[str, Any]:
    """Everything the ADR reports about one model; labels are strings here."""
    model = model_from(states[last], index)
    accuracy, error = instrument.intact(model)
    subsets = instrument.subsets(model)
    return {
        "copy_accuracy": accuracy, "gate_max_error": error,
        "old_rule_confirms": instrument.old_rule(model),
        "subsets": subsets, "label": smallest_sufficient(subsets),
        "label_resample": smallest_sufficient(instrument.subsets(model, resample=True)),
        "history": {e: smallest_sufficient(instrument.subsets(model_from(s, index)))
                    for e, s in states.items() if e != last},
    }


def manifest_rows(measured: list[dict[str, Any]], first_copy: list[int]) -> list[dict[str, float]]:
    """Numbers only, the same keys for every model. `label_index*` is a position in `LABELS`."""
    rows = []
    for m, epoch in zip(measured, first_copy):
        row = {
            "copy_accuracy": m["copy_accuracy"], "copies": float(m["copy_accuracy"] >= COPIES),
            "gate_max_error": m["gate_max_error"], "first_copy_epoch": float(epoch),
            "old_rule_confirms": float(m["old_rule_confirms"]),
            "same_label_resample": float(m["label"] == m["label_resample"]),
            **{f"keep_{s or 'none'}": a for s, a in m["subsets"].items()},
            **{f"label_{n}": float(m["label"] == n) for n in LABELS},
            "label_index": float(LABELS.index(m["label"])),
            "label_index_resample": float(LABELS.index(m["label_resample"])),
        }
        for e, name in m["history"].items():
            row[f"same_label_at_{e}"] = float(name == m["label"])
            row[f"label_index_at_{e}"] = float(LABELS.index(name))
        rows.append(row)
    return rows


def measure(path: Path, out: Path) -> int:
    start, instrument = time.monotonic(), Instrument()
    weights = torch.load(path, map_location="cpu", weights_only=True)
    known_models_gate(instrument, weights["known"])
    run = weights["census"]
    if run["git_dirty"]:
        raise SystemExit("the models were trained on a dirty tree: no verdict")
    cache = path.with_suffix(".measured.json")  # an interrupted measurement resumes here
    done: dict[str, Any] = json.loads(cache.read_text()) if cache.is_file() else {}
    for i, seed in enumerate(run["seeds"]):
        if str(seed) not in done:
            done[str(seed)] = measure_model(run["states"], i, run["epochs"], instrument)
            cache.write_text(json.dumps(done))
        logger.info(f"seed {seed}: {done[str(seed)]['label']}")
    measured = [done[str(s)] for s in run["seeds"]]
    if max(m["gate_max_error"] for m in measured) > GATE_ERROR:
        raise SystemExit("instrument gate failed: the split forward pass is not the model")
    copying = [m for m in measured if m["copy_accuracy"] >= COPIES]
    result = verdicts([m["label"] for m in copying], [m["old_rule_confirms"] for m in copying])
    rows = [{**r, **result} for r in manifest_rows(measured, run["first_copy_epoch"])]
    counts = Counter(m["label"] for m in copying)
    shares = "; ".join(
        "{} {}/{} [{:.2f}, {:.2f}]".format(k, c, len(copying), *wilson(c, len(copying)))
        for k, c in counts.most_common())
    manifest = ResultsManifest.from_run(
        experiment="circuit_census", seeds=run["seeds"],
        args={"adr": "0052", "epochs": run["epochs"], "data_seed": DATA_SEED,
              "n_sequences": N_SEQUENCES, "train_git_sha": run["git_sha"],
              "train_device": run["device"], "train_torch": run["torch"],
              "train_seconds": run["seconds"]},
        per_seed_metrics=rows, aggregate=aggregate_metrics(rows),
        wall_clock_seconds=time.monotonic() - start, device="cpu",
        n_parameters=count_parameters(model_from(run["states"][run["epochs"]], 0)),
        notes=f"{len(copying)} of {len(measured)} models copy. Labels: {shares}. "
              f"Verdicts: {result}",
    )
    manifest.save(out)
    logger.info(manifest.notes)
    if out != RECORD:
        problems = different_from_record(rows, RECORD)
        logger.info("\n".join(problems) or f"every number is the one published in {RECORD}")
        return int(bool(problems))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["train", "pack", "fetch", "measure"])
    parser.add_argument("--checkpoint", type=Path, default=CKPT, help="output of `train`")
    parser.add_argument("--weights", type=Path, default=WEIGHTS)
    parser.add_argument("--manifest-path", type=Path,
                        default=Path("results/probe_circuit_census.json"))
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(message)s")
    if args.command == "measure":
        return measure(args.weights, args.manifest_path)
    if args.command == "fetch":
        fetch(WEIGHTS_URL, args.weights, WEIGHTS_SHA256)
        return 0
    if args.command == "pack":
        logger.info(f"{args.weights}: sha256 {pack(args.checkpoint, args.weights)}")
        return 0
    if not torch.cuda.is_available():
        raise SystemExit("training the census needs a GPU: see docs/agents/gpu-runs.md")
    device = torch.device("cuda")
    n = census_size(lambda k: projected_hours(k, device))
    train(list(range(FIRST_SEED, FIRST_SEED + n)), EPOCHS, SNAPSHOTS, device, args.checkpoint)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

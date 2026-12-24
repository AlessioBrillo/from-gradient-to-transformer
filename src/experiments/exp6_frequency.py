"""Capstone: does the model that generalizes add with a few frequencies? (ADR-0053)

The selection, the gate and the verdict were fixed in the ADR before this code was written.

    uv run python -m src.experiments.exp6_frequency
"""

from __future__ import annotations

import logging
import time
from collections.abc import Callable, Sequence
from pathlib import Path

import torch
import yaml

from src.experiments.exp2_frequency import CKPT as GROKKING_CKPT
from src.experiments.exp2_frequency import filter_embedding
from src.experiments.exp2_frequency import load as load_grokking
from src.experiments.exp2_grokking import fourier_energy_sparsity
from src.experiments.exp2_grokking import make_modular_addition_data as grokking_data
from src.experiments.exp6_capstone import make_modular_addition_data as capstone_data
from src.experiments.runner import aggregate_metrics
from src.models.decoder_only_transformer import DecoderOnlyTransformer
from src.results import ResultsManifest, count_parameters

logger = logging.getLogger(__name__)

# --- Frozen by ADR-0053 ------------------------------------------------------------------
SEEDS, STEP = (0, 1, 2), 20000
MAX_FREQUENCIES, SUFFICIENT, NECESSARY, MIN_SEEDS, N_RANDOM = 13, 0.9, 0.5, 2, 10
# -----------------------------------------------------------------------------------------
CKPT = Path("results/remote/capstone-joint/output/repo/checkpoints")
CONFIG = Path("configs/capstone.yaml")
#: Logits for the answer, given the number embeddings and the `(n, 2)` operands.
Answer = Callable[[torch.Tensor, torch.Tensor], torch.Tensor]


@torch.no_grad()
def score(answer: Answer, numbers: torch.Tensor, pairs: torch.Tensor,
          keep: Sequence[int]) -> tuple[float, float]:
    """(loss, accuracy) on `pairs` with only the frequencies `keep` in the number embeddings."""
    logits, target = answer(filter_embedding(numbers, keep), pairs), pairs.sum(1) % len(numbers)
    accuracy = float((logits.argmax(-1) == target).double().mean())
    return float(torch.nn.functional.cross_entropy(logits, target)), accuracy


def causal_frequencies(answer: Answer, numbers: torch.Tensor, train: torch.Tensor,
                       held_out: torch.Tensor) -> dict[str, float]:
    """The ADR-0053 quantities of one model."""
    every = list(range(1, (len(numbers) - 1) // 2 + 1))
    without = {k: score(answer, numbers, train, [f for f in every if f != k])[0] for k in every}
    order = sorted(every, key=lambda k: -without[k])
    n = next((n for n in every if score(answer, numbers, train, order[:n])[1] >= SUFFICIENT),
             len(every))
    # Added after the verdict, descriptive: the set size that reaches 0.9 on new equations.
    n_new = next((k for k in every
                  if score(answer, numbers, held_out, order[:k])[1] >= SUFFICIENT), len(every))
    generator = torch.Generator().manual_seed(0)
    random = [score(answer, numbers, held_out,
                    [every[i] for i in torch.randperm(len(every), generator=generator)[:n]])[1]
              for _ in range(N_RANDOM)]
    energy = fourier_energy_sparsity(numbers, len(numbers))
    share = energy["energy_per_freq"] / energy["energy_per_freq"].sum()
    return {
        "full": score(answer, numbers, held_out, every)[1],
        "n_causal": float(n),
        "n_held_out_90": float(n_new),
        "keep": score(answer, numbers, held_out, order[:n])[1],
        "drop": score(answer, numbers, held_out, order[n:])[1],
        "random_max": max(random),
        "k_energy_90": float(energy["k_energy_90"]),
        "energy_share_causal": float(sum(share[k - 1] for k in order[:n])),
    }


def sparse_in_function(m: dict[str, float]) -> bool:
    return (m["n_causal"] <= MAX_FREQUENCIES and m["keep"] >= SUFFICIENT
            and m["drop"] <= NECESSARY)


def grokking_gate(seed: int) -> dict[str, float]:
    """The procedure on a Rung 2 model whose sparse circuit is known."""
    model = load_grokking(GROKKING_CKPT / "nanda" / f"exp2_checkpoint_seed{seed}.pt")
    train, held_out = (d.tensors[0] for d in grokking_data(model.modulus, 0.3, seed))

    def answer(numbers: torch.Tensor, pairs: torch.Tensor) -> torch.Tensor:
        model.embed.weight.data = numbers
        logits: torch.Tensor = model(pairs)[0]
        return logits

    return causal_frequencies(answer, model.embed.weight.data, train, held_out)


def capstone_answer(model: DecoderOnlyTransformer, modulus: int) -> Answer:
    """The answer is read at the second operand; the model is causal, so two tokens are enough."""
    def answer(numbers: torch.Tensor, pairs: torch.Tensor) -> torch.Tensor:
        model.embed.weight.data[:modulus] = numbers
        logits: torch.Tensor = model(pairs)[0][:, 1]
        return logits

    return answer


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    if not CKPT.is_dir():
        raise SystemExit(f"{CKPT} is missing: downloaded data, see docs/agents/gpu-runs.md")
    start = time.monotonic()
    for seed in SEEDS:
        known = grokking_gate(seed)
        logger.info(f"known model {seed}: {known}")
        if known["n_causal"] > MAX_FREQUENCIES or known["keep"] < SUFFICIENT:
            raise SystemExit("instrument gate failed on a model with a known circuit: no verdict")
    cfg = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
    task, modulus = cfg["task"], cfg["task"]["modular"]["modulus"]
    arch = {k: cfg["model"][k] for k in ("d_model", "n_layers", "n_heads", "d_mlp",
                                         "rotary_base", "rmsnorm_eps")}
    rows, n_parameters = [], 0
    for seed in SEEDS:
        model = DecoderOnlyTransformer(
            vocab_size=task["induction"]["vocab_size"] + modulus + 10, dropout=0.0, **arch)
        state = torch.load(CKPT / f"exp6_capstone_seed{seed}_step{STEP}.pt", map_location="cpu")
        model.load_state_dict(state["model"])
        model.eval()
        n_parameters = count_parameters(model)
        train, held_out = (d.tensors[0][:, :2] for d in capstone_data(
            modulus, task["modular"]["train_fraction"], task["induction"]["seq_len"], seed))
        numbers = model.embed.weight.data[:modulus].clone()
        row = causal_frequencies(capstone_answer(model, modulus), numbers, train, held_out)
        if row["full"] < SUFFICIENT:
            raise SystemExit(f"seed {seed} does not generalize ({row['full']:.3f}): no verdict")
        row["sparse_in_function"] = float(sparse_in_function(row))
        rows.append(row)
        logger.info(f"seed {seed}: {row}")
    passed = sum(r["sparse_in_function"] for r in rows) >= MIN_SEEDS
    for row in rows:
        row["adr0053_pass"] = float(passed)
    ResultsManifest.from_run(
        experiment="capstone_causal_frequencies", seeds=list(SEEDS),
        args={"adr": "0053", "checkpoints": CKPT.as_posix(), "step": STEP,
              "max_frequencies": MAX_FREQUENCIES},
        per_seed_metrics=rows, aggregate=aggregate_metrics(rows),
        wall_clock_seconds=time.monotonic() - start, device="cpu", n_parameters=n_parameters,
        notes=f"ADR-0053 {'PASS' if passed else 'FAIL'}; redundant on "
              f"{sum(r['keep'] >= SUFFICIENT and r['drop'] > NECESSARY for r in rows)} seeds",
    ).save(Path("results/capstone_causal_frequencies.json"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

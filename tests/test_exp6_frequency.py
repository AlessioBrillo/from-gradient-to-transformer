"""ADR-0053: the procedure must find a planted answer, and only that one."""

from __future__ import annotations

import itertools
import math

import torch

from src.experiments import exp6_frequency as ef
from src.models.decoder_only_transformer import DecoderOnlyTransformer

P = 29


def _planted(
    keys: tuple[int, ...], noise: float, hard: bool = True
) -> tuple[ef.Answer, torch.Tensor]:
    """An adder that reads only the frequencies `keys`, in embeddings where the others are louder.

    `hard` adds a fixed disturbance to the logits, so that one frequency alone is not enough.
    """
    t = torch.arange(P).float()
    waves = torch.stack([f(2 * math.pi * k * t / P) for k in range(1, P // 2 + 1)
                         for f in (torch.cos, torch.sin)], dim=1)
    loud = torch.full((P // 2,), noise)
    loud[[k - 1 for k in keys]] = 1.0
    numbers = waves * loud.repeat_interleave(2)
    disturbance = torch.randn(P, P, P, generator=torch.Generator().manual_seed(0))

    def answer(e: torch.Tensor, pairs: torch.Tensor) -> torch.Tensor:
        logits = disturbance[pairs[:, 0], pairs[:, 1]] * float(hard)
        for k in keys:
            (ca, sa), (cb, sb) = (e[pairs[:, i]][:, 2 * k - 2 : 2 * k].T for i in (0, 1))
            c, s = ca * cb - sa * sb, sa * cb + ca * sb
            w = 2 * math.pi * k * t / P
            logits += 4 * (c[:, None] * w.cos() + s[:, None] * w.sin())
        return logits

    return answer, numbers


def test_a_planted_circuit_is_found_under_louder_unused_frequencies() -> None:
    pairs = torch.tensor(list(itertools.product(range(P), repeat=2)))
    answer, numbers = _planted((2, 5, 11), noise=3.0)
    m = ef.causal_frequencies(answer, numbers, pairs[::2], pairs[1::2])
    assert m["full"] == 1.0 and m["n_causal"] <= 3 and m["keep"] >= 0.9 and m["drop"] <= 0.1
    assert m["k_energy_90"] > 9  # the energy rule is fooled by the loud unused ones
    assert ef.sparse_in_function(m) and m["n_held_out_90"] <= 3


def test_a_redundant_circuit_keeps_working_without_the_selected_set() -> None:
    pairs = torch.tensor(list(itertools.product(range(P), repeat=2)))
    answer, numbers = _planted((2, 5, 11), noise=1.0, hard=False)
    m = ef.causal_frequencies(answer, numbers, pairs[::2], pairs[1::2])
    assert m["keep"] >= 0.9 and m["drop"] >= 0.9 and not ef.sparse_in_function(m)


def test_the_rule_needs_all_three_conditions() -> None:
    good = {"n_causal": 13.0, "keep": 0.9, "drop": 0.5}
    assert ef.sparse_in_function(good)
    for bad in ({"n_causal": 14.0}, {"keep": 0.89}, {"drop": 0.51}):
        assert not ef.sparse_in_function({**good, **bad})


def test_only_the_number_rows_of_the_capstone_are_filtered() -> None:
    torch.manual_seed(0)
    model = DecoderOnlyTransformer(vocab_size=40, d_model=16, n_layers=1, n_heads=2, d_mlp=16)
    model.eval()
    before = model.embed.weight.detach().clone()
    pairs = torch.tensor([[1, 2], [3, 4]])
    with torch.no_grad():
        intact = model(pairs)[0][:, 1]
        same = ef.capstone_answer(model, P)(before[:P], pairs)
        ef.capstone_answer(model, P)(torch.zeros(P, 16), pairs)
    assert torch.equal(intact, same)
    assert torch.equal(model.embed.weight[P:], before[P:])
    assert model.embed.weight[:P].abs().sum() == 0

"""ADR-0054: the split must be exact, and each part must see only its own source."""

from __future__ import annotations

from typing import cast

import pytest
import torch

from src.experiments import exp15_repair_sources as rs
from src.models.gpt2 import GPT2, GPT2Block, GPT2Config


def _model_and_batch() -> tuple[GPT2, tuple[torch.Tensor, ...]]:
    torch.manual_seed(0)
    cfg = GPT2Config(vocab_size=50, n_positions=12, d_model=24, n_layers=3, n_heads=3)
    model = GPT2(cfg).eval()
    for p in model.parameters():
        p.data = p.data * 3  # large weights: every path matters, the scale too
    clean, corrupt = torch.randint(0, 50, (2, 5, 9))
    return model, (clean, corrupt, torch.arange(5), torch.arange(5, 10))


def test_the_split_leaves_no_remainder_and_every_part_is_alive() -> None:
    model, batch = _model_and_batch()
    effects = rs.split_effects(model, batch, [(0, 1), (1, 2)])
    for parts in effects.values():
        total = float(parts["total"])
        assert total == pytest.approx(float(sum(parts[p] for p in rs.PARTS)), abs=2e-3)
        assert all(abs(float(parts[p])) > 1e-3 for p in rs.PARTS)


def test_a_silenced_source_contributes_nothing() -> None:
    model, batch = _model_and_batch()
    for block in model.blocks:
        cast(torch.nn.Linear, cast(GPT2Block, block).mlp[2]).weight.data.zero_()
    parts = rs.split_effects(model, batch, [(0, 1)])[(0, 1)]
    assert float(parts["M"]) == pytest.approx(0, abs=1e-5) and abs(float(parts["H"])) > 1e-3
    last = rs.split_effects(model, batch, [(2, 0)])[(2, 0)]
    assert float(last["H"]) == 0.0  # no attention layer comes after the last one


def test_patching_a_run_with_itself_changes_nothing() -> None:
    model, (clean, _, io, s) = _model_and_batch()
    parts = rs.split_effects(model, (clean, clean, io, s), [(1, 0)])[(1, 0)]
    assert all(abs(float(v)) < 1e-4 for v in parts.values())


def test_hidden_shares_are_right_for_either_sign() -> None:
    row = {"L9H6_D": -2.0, "L9H6_H": 1.0, "L9H6_M": 0.5, "L9H6_S": 0.0,
           "L9H9_D": 2.0, "L9H9_H": -1.0, "L9H9_M": -0.5, "L9H9_S": 0.0}
    c = rs.hidden(row, [(9, 6), (9, 9)])
    assert c == pytest.approx({"c_H": 0.5, "c_M": 0.25, "c_S": 0.0, "c": 0.75})
    assert rs.heads_hide_it(c)
    assert not rs.heads_hide_it({"c": 0.8, "c_H": 0.3})
    assert not rs.heads_hide_it({"c": 0.4, "c_H": 0.4})


def test_controls_are_the_strongest_heads() -> None:
    heads = [(9, h) for h in range(12)] + [(10, h) for h in range(3)]
    row = {f"L{a}H{b}_D": (-1.0) ** b * (a * 12 + b) for a, b in heads}
    assert (9, 0) not in rs.strongest_unnamed(row, heads)
    assert len(rs.strongest_unnamed(row, heads)) == 12

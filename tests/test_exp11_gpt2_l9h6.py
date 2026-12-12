"""ADR-0042 path effects, on a tiny random GPT-2 (no download)."""

import pytest
import torch
from torch import nn

from src.experiments.exp10_gpt2_atp import Batch, patching_effects
from src.experiments.exp11_gpt2_l9h6 import NAMED_RECEIVERS, SENDER, path_effects, verdict
from src.models.gpt2 import GPT2, GPT2Config


def tiny() -> GPT2:
    torch.manual_seed(0)
    model = GPT2(GPT2Config(vocab_size=50, n_positions=16, d_model=32, n_layers=2, n_heads=4))
    for p in model.parameters():
        p.requires_grad_(False)
    return model.eval()


def batch(shift: int) -> Batch:
    g = torch.Generator().manual_seed(1)
    clean = torch.randint(0, 50, (6, 10), generator=g)
    corrupt = clean.clone()
    corrupt[:, 4] = (corrupt[:, 4] + shift) % 50
    return clean, corrupt, torch.full((6,), 3), torch.full((6,), 7)


def test_identical_runs_have_no_effect() -> None:
    total, direct, indirect = path_effects(tiny(), batch(0), (0, 1))
    assert abs(float(total)) < 1e-6 and abs(float(direct)) < 1e-6
    assert all(abs(float(v)) < 1e-6 for v in indirect.values())
    assert set(indirect) == {(1, h) for h in range(4)}  # only later layers receive


def test_total_is_the_activation_patching_of_adr0040() -> None:
    model, b = tiny(), batch(1)
    total, _, _ = path_effects(model, b, (0, 2))
    assert torch.isclose(total, patching_effects(model, b)[0, 2], atol=1e-6)


def test_direct_plus_indirect_is_total_when_the_rest_is_linear() -> None:
    """No MLPs and no final LayerNorm: the only paths are direct and through one head."""
    model, b = tiny(), batch(1)
    for block in model.blocks:
        for p in block.mlp.parameters():
            p.zero_()
    model.ln_f = nn.Identity()
    total, direct, indirect = path_effects(model, b, (0, 2))
    assert abs(float(total)) > 1e-5  # the corruption does something
    assert torch.isclose(total, direct + sum(indirect.values()), atol=1e-5)


def row(total: float, direct: float, named: float) -> dict[str, float]:
    tag = f"L{SENDER[0]}H{SENDER[1]}"
    return {f"{tag}_total": total, f"{tag}_direct": direct, f"{tag}_indirect_named": named}


def test_verdict_needs_half_of_the_gap_and_the_same_sign() -> None:
    assert verdict([row(0.3, -0.5, 0.5)])  # gap 0.8, named 0.5
    assert not verdict([row(0.3, -0.5, 0.3)])  # too small
    assert not verdict([row(0.3, -0.5, -0.5)])  # wrong sign
    with pytest.raises(ValueError):
        verdict([row(float("nan"), 0.0, 0.0)])


def test_named_receivers_are_downstream_of_the_sender() -> None:
    assert all(layer > SENDER[0] for layer, _ in NAMED_RECEIVERS)
    assert len(set(NAMED_RECEIVERS)) == len(NAMED_RECEIVERS) == 8

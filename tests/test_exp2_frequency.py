import math

import torch

from src.experiments import exp2_frequency as exp
from src.models.one_layer_transformer import OneLayerTransformer


def _wave(p: int, k: int) -> torch.Tensor:
    angle = 2 * math.pi * k * torch.arange(p) / p
    return torch.stack([angle.cos(), angle.sin()], dim=1)


def test_the_filter_keeps_whole_conjugate_pairs() -> None:
    """Keeping k without P-k would halve the wave, the trap of a single-bin projection."""
    embed = 1.0 + _wave(13, 3) + 0.5 * _wave(13, 5)
    assert torch.allclose(exp.filter_embedding(embed, [3]), 1.0 + _wave(13, 3), atol=1e-5)
    assert torch.allclose(exp.filter_embedding(embed, range(1, 7)), embed, atol=1e-5)
    assert torch.allclose(exp.filter_embedding(embed, []), torch.ones(13, 2), atol=1e-5)


def test_analysis_restores_the_model_and_indexes_subsets_by_bit() -> None:
    torch.manual_seed(0)
    model = OneLayerTransformer(8, 16, 2, 13).eval()
    before = model.embed.weight.data.clone()
    pairs = torch.cartesian_prod(torch.arange(13), torch.arange(13))
    metrics, order, _ = exp.analyse(model, pairs)
    assert sorted(order) == list(range(1, 7)) and 0 <= metrics["keep_key"] <= 1
    table = exp.subsets(model, pairs, order[:2])
    assert table[2] == round(exp.accuracy(model, pairs, [order[1]]), 4)
    assert torch.equal(model.embed.weight.data, before)

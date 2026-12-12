"""ADR-0040 attribution patching, on a tiny random GPT-2 (no download)."""

import numpy as np
import pytest
import torch

from src.experiments.exp10_gpt2_atp import (
    Batch,
    atp_scores,
    compare,
    patching_effects,
    per_head,
    spearman,
    verdict,
)
from src.models.gpt2 import GPT2, GPT2Config


def tiny() -> GPT2:
    torch.manual_seed(0)
    model = GPT2(GPT2Config(vocab_size=50, n_positions=16, d_model=32, n_layers=2, n_heads=4))
    for p in model.parameters():
        p.requires_grad_(False)
    return model.eval()


def batch(corrupt_shift: int) -> Batch:
    g = torch.Generator().manual_seed(1)
    clean = torch.randint(0, 50, (6, 10), generator=g)
    corrupt = clean.clone()
    corrupt[:, 4] = (corrupt[:, 4] + corrupt_shift) % 50
    return clean, corrupt, torch.full((6,), 3), torch.full((6,), 7)


def test_identical_runs_have_no_effect() -> None:
    model, b = tiny(), batch(0)
    assert torch.allclose(atp_scores(model, b), torch.zeros(2, 4), atol=1e-6)
    assert torch.allclose(patching_effects(model, b), torch.zeros(2, 4), atol=1e-6)


def test_atp_tracks_patching_for_a_small_change() -> None:
    """With a one-token corruption on a small random model, the linear estimate is close."""
    model, b = tiny(), batch(1)
    atp, exact = atp_scores(model, b).numpy(), patching_effects(model, b).numpy()
    assert np.abs(exact).max() > 1e-4  # the corruption does something
    assert np.allclose(atp, exact, rtol=0.2, atol=0.2 * np.abs(exact).max())


def test_compare_on_identical_rankings() -> None:
    x = np.random.default_rng(0).normal(size=(12, 12))
    m = compare(x, x)
    assert m["spearman"] == 1.0 and m["top10_overlap"] == 10 and m["sign_flips_top20"] == 0
    assert m["atp_rank_9_6"] == m["patch_rank_9_6"]
    assert spearman(x.ravel(), -x.ravel()) == -1.0


def test_a_nan_is_not_a_fail() -> None:
    row = {"spearman": float("nan"), "name_movers_in_atp_top10": 3.0}
    with pytest.raises(ValueError):
        verdict([row])
    assert verdict([{"spearman": 0.9, "name_movers_in_atp_top10": 2.0}])


def test_per_head_keys_follow_layer_then_head() -> None:
    assert per_head("atp", np.array([[1.0, 2.0], [3.0, 4.0]])) == {
        "atp_0_0": 1.0,
        "atp_0_1": 2.0,
        "atp_1_0": 3.0,
        "atp_1_1": 4.0,
    }

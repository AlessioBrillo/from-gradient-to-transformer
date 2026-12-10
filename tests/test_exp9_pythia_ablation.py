"""ADR-0039 instrument on a tiny random GPT-NeoX (no download)."""

import pytest
import torch

transformers = pytest.importorskip("transformers")

from src.experiments.exp8_pythia_formation import NeoXAdapter  # noqa: E402
from src.experiments.exp9_pythia_ablation import (  # noqa: E402
    ablate_head,
    control_heads,
    reference_means,
    verdict,
)


def tiny() -> NeoXAdapter:
    torch.manual_seed(0)
    config = transformers.GPTNeoXConfig(
        vocab_size=50,
        hidden_size=16,
        num_hidden_layers=2,
        num_attention_heads=4,
        intermediate_size=32,
        attn_implementation="eager",
    )
    return NeoXAdapter(transformers.GPTNeoXForCausalLM(config).eval())


def dense_input(model: NeoXAdapter, tokens: torch.Tensor) -> torch.Tensor:
    seen: list[torch.Tensor] = []
    handle = model.blocks[1].attention.dense.register_forward_pre_hook(
        lambda _m, args: seen.append(args[0].clone())
    )
    model(tokens)
    handle.remove()
    return seen[0]


@torch.no_grad()
def test_zero_ablation_touches_only_that_head() -> None:
    model, tokens = tiny(), torch.arange(8).unsqueeze(0)
    before = dense_input(model, tokens)
    with ablate_head(model, 1, 2):
        after = dense_input(model, tokens)  # this hook runs after the ablating one
    assert torch.all(after[..., 8:12] == 0)
    assert torch.equal(after[..., :8], before[..., :8])
    assert torch.equal(after[..., 12:], before[..., 12:])


@torch.no_grad()
def test_mean_of_the_input_itself_changes_nothing() -> None:
    model, tokens = tiny(), torch.arange(8).unsqueeze(0)
    means = reference_means(model, tokens)
    base = model(tokens)[0]
    with ablate_head(model, 0, 1, means=means):
        assert torch.allclose(model(tokens)[0], base)
    with ablate_head(model, 0, 1):
        assert not torch.allclose(model(tokens)[0], base)


def test_controls_and_verdict() -> None:
    controls = control_heads((3, 6), 6, 8)
    assert len(set(controls)) == 20 and (3, 6) not in controls
    assert verdict([0.2, 0.2], [0.05, 0.05])
    assert not verdict([0.05, 0.05], [0.01, 0.01])  # below the threshold
    assert not verdict([0.2, 0.2], [0.3, 0.3])  # no better than random heads
    with pytest.raises(ValueError):
        verdict([float("nan")], [0.01])  # a broken measurement is not a FAIL

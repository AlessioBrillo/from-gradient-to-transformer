"""ADR-0037: the verdict rules on hand-built curves, and the adapter on a tiny random GPT-NeoX."""

import pytest

from src.experiments.exp8_pythia_formation import CHECKPOINTS, NeoXAdapter, measure, verdicts


def curve(form_at: int, jump_at: int, content: float) -> list[dict[str, float]]:
    return [
        {
            "periodic_mass": 0.6 if i >= form_at else 0.05,
            "content_mass": content if i >= form_at else 0.0,
            "icl_gain": 2.0 if i >= jump_at else 0.0,
        }
        for i in range(len(CHECKPOINTS))
    ]


def test_verdicts() -> None:
    assert verdicts(curve(8, 9, 0.4)) == (8, True, True)
    assert verdicts(curve(8, 11, 0.2)) == (8, False, False)  # jump too late, ratio 1/3
    assert verdicts(curve(len(CHECKPOINTS), 3, 0.4)) == (None, False, False)


def test_measure_on_tiny_random_model() -> None:
    transformers = pytest.importorskip("transformers")
    cfg = transformers.GPTNeoXConfig(
        vocab_size=50304,
        hidden_size=16,
        num_hidden_layers=2,
        num_attention_heads=2,
        intermediate_size=32,
        max_position_embeddings=128,
        attn_implementation="eager",
    )
    model = NeoXAdapter(transformers.GPTNeoXForCausalLM(cfg).eval())
    out = measure(model, seed=0, n=2)
    assert 0.0 <= out["periodic_mass"] <= 1.0
    assert 0.0 <= out["content_mass"] <= 1.0
    assert abs(out["icl_gain"]) < 1.0  # a random model learns nothing from the repeat

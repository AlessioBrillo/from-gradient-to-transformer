"""Known-answer checks for the ADR-0044 measures."""

import math

import torch

from src.experiments.exp2_progress import key_projection, seed_verdict

P = 13


def _wave(k: int) -> torch.Tensor:
    """(P², P) logits cos(2πk(a+b-c)/P): the output of an ideal single-frequency circuit."""
    a = torch.arange(P).repeat_interleave(P)
    b = torch.arange(P).repeat(P)
    total = (a + b)[:, None] - torch.arange(P)[None, :]
    return torch.cos(2 * math.pi * k * total / P)


def test_the_projection_keeps_the_key_frequency_and_nothing_else() -> None:
    key, other = _wave(3), _wave(5)
    kept = key_projection(key + other, P, [3])
    assert torch.allclose(kept, key, atol=1e-5)
    assert torch.allclose(key + other - kept, other, atol=1e-5)


def _row(epoch: int, train_acc: float, val_acc: float, val: float, restricted: float,
         excluded: float) -> dict[str, float]:
    return {"epoch": float(epoch), "train_acc": train_acc, "val_acc": val_acc, "val_loss": val,
            "restricted_loss": restricted, "excluded_loss": excluded, "train_loss": 0.01}


def test_the_verdict_needs_restricted_to_lead_and_excluded_to_rise() -> None:
    curve = [
        _row(100, 1.0, 0.1, 8.0, 8.0, 0.02),
        _row(200, 1.0, 0.3, 7.0, 3.0, 0.50),
        _row(300, 1.0, 0.6, 3.0, 1.0, 1.00),
        _row(400, 1.0, 1.0, 0.1, 0.1, 2.00),
    ]
    out = seed_verdict(curve)
    assert (out["t_restricted_half"], out["t_val_half"], out["seed_pass"]) == (200.0, 300.0, 1.0)
    for row in curve:
        row["restricted_loss"] = row["val_loss"]
    assert seed_verdict(curve)["seed_pass"] == 0.0
    assert seed_verdict(curve[:3])["t_gen"] == -1.0

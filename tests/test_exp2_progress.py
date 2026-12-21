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


def test_a_tiny_run_trains_measures_and_records(tmp_path, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """The whole pipeline at P=13: train, snapshot, measure, cache, aggregate, write the record."""
    import json

    from src.experiments import exp2_progress as ep

    monkeypatch.setattr(ep, "MODULUS", 13)
    monkeypatch.setattr(ep, "EVERY", 5)
    monkeypatch.setattr(ep, "EPOCHS", 10)
    monkeypatch.setattr(ep, "CACHE", tmp_path / "cache")
    monkeypatch.chdir(tmp_path)
    (tmp_path / "results").mkdir()
    (tmp_path / "portfolio" / "figures").mkdir(parents=True)
    assert ep.main([]) == 0
    record = json.loads((tmp_path / "results" / "grokking_progress_p113.json").read_text("utf-8"))
    assert record["seeds"] == [0, 1, 2] and record["args"]["epochs"] == 10
    assert (tmp_path / "portfolio" / "figures" / "exp2_restricted_excluded.png").is_file()
    assert len(list((tmp_path / "cache").glob("seed*_10_p13_every5.json"))) == 3
    assert ep.main(["--seed", "1"]) == 0  # a cached seed is not trained again

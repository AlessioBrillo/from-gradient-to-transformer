"""ADR-0052: the fast paths must equal the slow ones, and the rules must do what the ADR says."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pytest
import torch

from src.experiments import exp14_circuit_census as census
from src.experiments.exp13_copy_channels import SPEC, split_logits
from src.experiments.induction_tasks import copy_queries, make_variable_tokens

CPU = torch.device("cpu")


def _sample(n: int, seed: int = 0) -> np.ndarray:
    return census.sample_tokens(n, torch.Generator().manual_seed(seed), CPU).numpy()


def test_fast_sequences_have_the_structure_of_the_original_ones() -> None:
    fast, slow = _sample(300), make_variable_tokens(SPEC, 300, 0)
    for tokens in (fast, slow):
        assert tokens.min() >= 0 and tokens.max() < SPEC.vocab_size
        key = tokens[:, : SPEC.key_len]
        assert all(len(set(row)) == SPEC.key_len for row in key)
        # Every token is new or a copy: key + filler distinct tokens in all.
        assert all(len(set(row)) == SPEC.key_len + SPEC.filler_total for row in tokens)
        assert set(copy_queries(tokens)["mask"].sum(1)) == {SPEC.n_copy_queries}


def test_fast_sequences_have_the_distances_of_the_original_ones() -> None:
    def shares(tokens: np.ndarray) -> np.ndarray:
        q = copy_queries(tokens)
        counts = np.bincount(q["distance"][q["mask"]], minlength=SPEC.seq_len)
        return counts / counts.sum()

    fast, slow = shares(_sample(3000)), shares(make_variable_tokens(SPEC, 3000, 1))
    control = shares(make_variable_tokens(SPEC, 3000, 2))
    # As close to the original as two draws of the original are to each other, with some room.
    assert np.abs(fast - slow).sum() < 1.6 * np.abs(control - slow).sum()


@pytest.mark.parametrize("clip", [1.0, 0.1])  # the first gradients are below 1: 0.1 clips them
def test_training_together_equals_training_alone(
    clip: float, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(census, "CLIP", clip)
    seeds, steps, epochs = (100, 101, 102), 4, 3
    batches = torch.from_numpy(_sample(3 * 8 * steps * epochs)).view(epochs, steps, 3, 8, -1)
    group = census.Group(seeds, epochs, CPU)
    alone = [census.new_model(s) for s in seeds]
    optimizers = [torch.optim.AdamW(m.parameters(), lr=census.LR,
                                    weight_decay=census.WEIGHT_DECAY) for m in alone]
    schedules = [torch.optim.lr_scheduler.CosineAnnealingLR(o, T_max=epochs) for o in optimizers]
    clipped = 0
    for epoch in batches:
        for batch in epoch:
            group.step(batch)
            for model, optimizer, tokens in zip(alone, optimizers, batch):
                optimizer.zero_grad()
                logits = model(tokens[:, :-1])[0]
                torch.nn.functional.cross_entropy(
                    logits.flatten(0, 1), tokens[:, 1:].flatten()).backward()
                norm = torch.nn.utils.clip_grad_norm_(model.parameters(), census.CLIP)
                clipped += int(norm > census.CLIP)
                optimizer.step()
        group.schedule.step()
        for s in schedules:
            s.step()
    assert (clipped > 0) == (clip < 1.0)
    for i, model in enumerate(alone):
        for name, p in model.named_parameters():
            assert torch.allclose(group.params[name][i], p, atol=2e-5), name


def test_the_label_is_the_smallest_sufficient_set() -> None:
    base = dict.fromkeys(census.SUBSETS, 0.1)
    assert census.smallest_sufficient({**base, "KV": 0.95, "QKV": 1.0}) == "KV"
    assert census.smallest_sufficient({**base, "K": 0.95, "KV": 0.95, "QKV": 1.0}) == "K"
    assert census.smallest_sufficient({**base, "K": 0.95, "Q": 0.95}) == "ambiguous"
    assert census.smallest_sufficient(base) == "none"
    assert census.smallest_sufficient(dict.fromkeys(census.SUBSETS, 1.0)) == "empty"


def test_the_verdicts_follow_the_adr() -> None:
    mixed = ["KV"] * 20 + ["Q"] * 5 + ["K"] * 5
    assert set(census.verdicts(mixed, [True] * 5 + [False] * 25).values()) == {1.0}
    uniform = census.verdicts(["KV"] * 29 + ["Q"], [True] * 20 + [False] * 10)
    assert uniform["no_single_circuit_pass"] == 0.0
    assert uniform["old_rule_misses_pass"] == 0.0
    assert census.verdicts(["none"] * 4 + ["KV"] * 26, [False] * 30)["label_works_pass"] == 0.0


def test_wilson_matches_published_values() -> None:
    low, high = census.wilson(5, 30)
    assert low == pytest.approx(0.0734, abs=1e-3) and high == pytest.approx(0.3356, abs=1e-3)


def test_the_size_rule_reads_speed_only() -> None:
    assert census.census_size(lambda n: 0.1 * n) == census.LARGE
    assert census.census_size(lambda n: 0.3 * n) == census.SMALL
    with pytest.raises(SystemExit):
        census.census_size(lambda n: float(n))


def test_resample_ablation_uses_another_sequence() -> None:
    model = census.new_model(0).eval()
    x = torch.from_numpy(_sample(4))[:, :-1]
    with torch.no_grad():
        assert torch.allclose(split_logits(model, x, "QKVD", resample=True), model(x)[0], atol=1e-5)
        assert not torch.allclose(split_logits(model, x, "", True), split_logits(model, x, ""))
        same = x[:1].expand(4, -1)  # every "other" sequence is the same one: nothing changes
        assert torch.allclose(split_logits(model, same, "", True), model(same)[0], atol=1e-5)


def test_a_tiny_census_runs_from_training_to_manifest(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(census, "git_provenance", lambda: ("abc1234", False))
    monkeypatch.setattr(census, "known_models_gate", lambda _i, _k: None)
    monkeypatch.setattr(census, "N_SEQUENCES", 8)
    monkeypatch.setattr(census, "COPIES", 0.0)
    monkeypatch.setattr(census, "KNOWN", {})
    ckpt, packed, out = tmp_path / "c.pt", tmp_path / "w.pt", tmp_path / "m.json"
    monkeypatch.setattr(census, "RECORD", out)
    census.train([100, 101], 2, (1, 2), CPU, ckpt, steps_per_epoch=1)
    monkeypatch.setattr(census.Instrument.__init__, "__defaults__", (8, 1052))
    census.pack(ckpt, packed)
    assert census.measure(packed, out) == 0
    record = json.loads(out.read_text())
    assert record["seeds"] == [100, 101] and record["args"]["train_git_sha"] == "abc1234"
    assert record["per_seed_metrics"][0]["label_none"] == 1.0
    assert "same_label_at_1" in record["aggregate"]
    index = int(record["per_seed_metrics"][0]["label_index"])
    assert census.LABELS[index] == "none"


def test_fetch_keeps_a_file_only_if_its_hash_is_the_published_one(tmp_path: Path) -> None:
    source, out = tmp_path / "source.pt", tmp_path / "new" / "weights.pt"
    source.write_bytes(b"weights")
    with pytest.raises(SystemExit, match="hash"):
        census.fetch(source.as_uri(), out, "0" * 64)
    assert not out.exists()
    good = hashlib.sha256(b"weights").hexdigest()
    census.fetch(source.as_uri(), out, good)
    assert out.read_bytes() == b"weights"
    census.fetch("file:///nowhere", out, good)  # already there: nothing is downloaded


def test_a_measurement_is_compared_with_the_record_number_by_number() -> None:
    rows = json.loads(census.RECORD.read_text(encoding="utf-8"))["per_seed_metrics"]
    assert census.different_from_record(rows, census.RECORD) == []
    changed = [{**rows[0], "label_index": rows[0]["label_index"] + 1}, *rows[1:]]
    assert len(census.different_from_record(changed, census.RECORD)) == 1

"""ADR-0056 and ADR-0057: the variants do what they say and the rules find what is planted."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import torch

from src.experiments import exp14_circuit_census as census
from src.experiments import exp16_circuit_origin as origin

CPU = torch.device("cpu")


def _states(path: Path, **options: object) -> dict[str, torch.Tensor]:
    census.train([100, 101], 4, (2,), CPU, path, steps_per_epoch=2, **options)  # type: ignore[arg-type]
    return torch.load(path, weights_only=True)["states"][2]


def test_the_new_options_leave_the_census_as_it_was(tmp_path: Path) -> None:
    """Stopping early and naming the default source of batches change nothing."""
    generator = torch.Generator().manual_seed(census.TRAIN_DATA_SEED)

    def same() -> torch.Tensor:
        return census.sample_tokens(2 * census.BATCH, generator, CPU).view(2, census.BATCH, -1)

    plain = _states(tmp_path / "a.pt")
    explicit = _states(tmp_path / "b.pt", stop=2, draw=same, weight_decay=census.WEIGHT_DECAY)
    assert all(torch.equal(plain[k], explicit[k]) for k in plain)
    other = _states(tmp_path / "c.pt", weight_decay=0.0)
    assert any(not torch.equal(plain[k], other[k]) for k in plain)


def test_models_of_one_stream_see_the_same_tokens_and_no_others() -> None:
    tokens = origin.grid_batches(CPU, (300, 301), per_stream=3, batch=4)()
    assert tokens.shape == (6, 4, origin.sample_tokens(1, torch.Generator(), CPU).shape[1])
    assert torch.equal(tokens[0], tokens[1]) and torch.equal(tokens[3], tokens[5])
    assert not torch.equal(tokens[0], tokens[3])


def test_a_stream_does_not_depend_on_which_others_are_trained() -> None:
    both = origin.grid_batches(CPU, (300, 301), per_stream=1, batch=4)()
    alone = origin.grid_batches(CPU, (301,), per_stream=1, batch=4)()
    assert torch.equal(both[1], alone[0])


def _grid(kind: str) -> np.ndarray:
    rng = np.random.default_rng(3)
    if kind == "rows":
        return np.repeat([[1.0]] * 3 + [[0.0]] * 9, 10, axis=1)
    if kind == "columns":
        return np.repeat([[1.0] * 3 + [0.0] * 7], 12, axis=0)
    return (rng.random((12, 10)) < 0.27).astype(float)


def test_the_permutation_test_finds_the_planted_cause_and_only_that() -> None:
    def p(kind: str) -> tuple[float, float]:
        grid = _grid(kind)
        return origin.permutation_p(grid, 1, 400), origin.permutation_p(grid, 0, 400)

    assert p("rows")[0] < origin.P_GRID < p("rows")[1]
    assert p("columns")[1] < origin.P_GRID < p("columns")[0]
    assert min(p("nothing")) > origin.P_GRID


def test_the_explained_shares_match_the_planted_cause() -> None:
    assert origin.explained(_grid("rows")) == pytest.approx((1.0, 0.0))
    assert origin.explained(_grid("columns")) == pytest.approx((0.0, 1.0))
    assert max(origin.explained(_grid("nothing"))) < 0.2
    with_a_hole = _grid("rows")
    with_a_hole[0, 0] = np.nan
    assert origin.explained(with_a_hole)[0] > 0.95
    assert origin.permutation_p(with_a_hole, 1, 200) < origin.P_GRID


def test_the_grid_gives_no_verdict_when_the_question_cannot_be_answered() -> None:
    clear = np.array([0.0] * 90 + [1.0] * 30)
    assert origin.grid_problem(120, clear) is None
    assert "copy" in str(origin.grid_problem(113, clear[:113]))
    assert "neither" in str(origin.grid_problem(120, np.array([0.5] * 7 + [0.0] * 83 + [1.0] * 30)))
    assert "share" in str(origin.grid_problem(120, np.zeros(120)))


def test_the_sign_test_draws_the_line_where_the_adr_says() -> None:
    passing = [(10, 2), (9, 1), (8, 1)]
    failing = [(10, 3), (9, 2), (8, 2), (0, 0)]
    assert all(origin.sign_test(a, b) < origin.P_TWINS for a, b in passing)
    assert all(origin.sign_test(a, b) >= origin.P_TWINS for a, b in failing)


def test_the_frozen_design_is_the_one_in_the_adrs() -> None:
    assert len(origin.INITS) * len(origin.STREAMS) == 120
    assert origin.TWINS == tuple(range(100, 130))
    used = {*range(6), *origin.TWINS}
    assert not used & {*origin.INITS, *origin.STREAMS}


@pytest.fixture
def tiny(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Any:
    """Both experiments at toy size, with every threshold open, so the whole path runs."""
    monkeypatch.setattr(census, "git_provenance", lambda: ("abc1234", False))
    monkeypatch.setattr(census.Instrument.__init__, "__defaults__", (8, census.DATA_SEED))
    for name, value in {
        "INITS": (200, 201), "STREAMS": (300, 301, 302), "GRID_SNAPSHOTS": (1, 2), "STOP": 2,
        "EARLY": 1, "EPOCHS": 2, "COPIES": 0.0, "MIN_COPYING": 0, "SHARE_RANGE": (0.0, 1.0),
        "MIN_PAIRS": 1, "PERMUTATIONS": 20,
        "CKPT": {k: tmp_path / f"{k}.pt" for k in origin.CKPT},
        "OUT": {k: tmp_path / f"{k}.json" for k in origin.OUT},
        "BRANCH_SNAPSHOTS": (2, 3, 4), "MIN_BRANCH_PAIRS": 1, "MIN_DRIFTING": 0,
    }.items():
        monkeypatch.setattr(origin, name, value)
    return tmp_path


def test_the_grid_runs_from_training_to_record(tiny: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(origin, "load_known_gate", lambda _i: {})
    census.train([200, 201] * 3, 4, (1, 2), CPU, origin.CKPT["grid"], steps_per_epoch=1, stop=2,
                 draw=origin.grid_batches(CPU, origin.STREAMS, 2),
                 extra={"streams": [300, 300, 301, 301, 302, 302]})
    assert origin.measure_grid() == 0
    record = json.loads((tiny / "grid.json").read_text())
    assert record["seeds"] == [200300, 201300, 200301, 201301, 200302, 201302]
    assert record["args"]["epochs"] == 4 and record["args"]["stopped_at"] == 2
    assert {"p_init", "p_data", "share_init_low", "keep_QK_at_1"} <= set(record["aggregate"])


def test_the_twins_run_from_training_to_record(tiny: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    first = tiny / "census.pt"
    for path, decay in ((first, 0.1), (origin.CKPT["twins"], 0.0)):
        census.train([100, 101], 2, (1, 2), CPU, path, steps_per_epoch=1, weight_decay=decay)
    monkeypatch.setattr(origin, "load_known_gate", lambda _i: torch.load(first, weights_only=True))
    assert origin.measure_twins() == 0
    record = json.loads((tiny / "twins.json").read_text())
    assert record["seeds"] == [100, 101] and record["args"]["weight_decay"] == 0.0
    assert record["aggregate"]["decay_weight_norm_at_1"]["mean"] > 0
    assert record["aggregate"]["decay_drives_drift_pass"]["mean"] == 0.0


def test_a_stopped_measurement_continues_and_never_joins_other_weights_or_code(
    tiny: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    state, measured = {"sha": "abc1234", "dirty": False, "stop_at": 2}, []
    monkeypatch.setattr(origin, "git_provenance", lambda: (state["sha"], state["dirty"]))
    origin.CKPT["grid"].write_bytes(b"weights")

    def one(i: int) -> dict[str, float]:
        if i == state["stop_at"]:
            raise KeyboardInterrupt
        measured.append(i)
        return {"value": i / 3}

    def run() -> list[int]:
        measured.clear()
        rows, _ = origin.in_pieces(["grid"], 4, one)
        assert rows == [{"value": i / 3} for i in range(4)]
        return list(measured)

    with pytest.raises(KeyboardInterrupt):
        run()
    kept = next(tiny.glob("grid.*.jsonl"))
    kept.write_text(kept.read_text() + '{"row": {"val')  # killed in the middle of a line
    state["stop_at"] = -1
    assert run() == [2, 3]
    assert run() == []
    state["dirty"] = True
    assert run() == [0, 1, 2, 3]
    state.update(dirty=False, sha="def5678")
    assert run() == [0, 1, 2, 3]
    origin.CKPT["grid"].write_bytes(b"other weights")
    assert run() == [0, 1, 2, 3]


def test_the_flip_test_is_exact_and_two_sided() -> None:
    assert origin.flip_test([1.0] * 6 + [0.0] * 6) == 2 / 2**6
    assert origin.flip_test([1.0] * 5 + [0.0] * 7) == 2 / 2**5 > origin.P_BRANCH
    assert origin.flip_test([-1.0] * 6) == 2 / 2**6
    assert origin.flip_test([0.0] * 12) == 1.0


def test_the_branch_starts_from_the_models_the_adr_names() -> None:
    cells = json.loads(Path("results/circuit_origin.json").read_text())["per_seed_metrics"]
    chosen = [cells[i] for i in origin.branch_points(cells)]
    assert len(chosen) == 28 and sum(c["value_free"] for c in chosen) == 18
    assert {c["init_seed"] for c in chosen} == set(origin.INITS)
    pairs = [(c["init_seed"], c["data_seed"]) for c in chosen]
    assert pairs[:4] == [(200, 300), (201, 302), (201, 303), (201, 300)]


def test_continuing_keeps_the_weights_and_the_learning_rate_of_the_schedule(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    rates: list[float] = []
    step = census.Group.step

    def watched(group: census.Group, tokens: torch.Tensor) -> None:
        rates.append(group.optimizer.param_groups[0]["lr"])
        step(group, tokens)

    monkeypatch.setattr(census.Group, "step", watched)
    whole, rest = tmp_path / "whole.pt", tmp_path / "rest.pt"
    census.train([100, 101], 4, (2, 4), CPU, whole, steps_per_epoch=1)
    at_2 = torch.load(whole, weights_only=True)["states"][2]
    census.train([100, 101], 4, (2, 4), CPU, rest, steps_per_epoch=1, start_from=at_2, begin=2)
    assert rates[4:] == rates[2:4]
    states = torch.load(rest, weights_only=True)["states"]
    assert all(torch.equal(states[2][k], at_2[k]) for k in at_2)
    assert any(not torch.equal(states[4][k], at_2[k]) for k in at_2)


def test_the_branch_runs_from_the_grid_to_record(tiny: Path,
                                                 monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(origin, "load_known_gate", lambda _i: {})
    monkeypatch.setattr(origin, "EARLY", 2)
    monkeypatch.setattr(origin, "EPOCHS", 4)
    census.train([200, 201] * 3, 4, (1, 2), CPU, origin.CKPT["grid"], steps_per_epoch=1, stop=2,
                 extra={"streams": [300, 300, 301, 301, 302, 302]})
    cells = [{"init_seed": i, "data_seed": s, "value_free": float(s < 302)}
             for s in (300, 301, 302) for i in (200, 201)]
    origin.OUT["grid"].write_text(json.dumps({"per_seed_metrics": cells}))
    for kind in origin.BRANCH_DECAY:
        origin.continue_grid(kind, CPU, steps_per_epoch=1)
    assert origin.measure_branch() == 0
    record = json.loads((tiny / "branch.json").read_text())
    assert record["seeds"] == [200300, 200301, 200302, 201300, 201301, 201302]
    first = record["per_seed_metrics"][0]
    assert first["decay_keep_KV_at_2"] == first["none_keep_KV_at_2"]
    assert first["decay_weight_norm_at_4"] < first["none_weight_norm_at_4"]
    moved = torch.load(origin.CKPT["branch-none"], weights_only=True)
    next(iter(moved["states"][2].values()))[0] += 1
    torch.save(moved, origin.CKPT["branch-none"])
    with pytest.raises(SystemExit, match="do not start"):
        origin.measure_branch()


def test_dirty_weights_are_refused_unless_their_hash_was_accepted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "w.pt"
    torch.save({"git_dirty": True}, path)
    with pytest.raises(SystemExit, match="dirty"):
        origin.load_run(path)
    monkeypatch.setattr(origin, "ACCEPTED_DIRTY", {hashlib.sha256(path.read_bytes()).hexdigest()})
    assert origin.load_run(path)["git_dirty"]

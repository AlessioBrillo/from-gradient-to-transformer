"""ADR-0055: labels must be the real next token, and shares must see planted features."""

from __future__ import annotations

import numpy as np

from src.experiments import exp5_copied_token as ct
from src.experiments.induction_tasks import TaskSpec, task_datasets


def test_the_copied_label_is_the_target_of_the_task() -> None:
    data, _ = task_datasets(TaskSpec.periodic(vocab_size=50, seq_len=64), 7, 1, 0)
    x, y = (t.numpy() for t in data.tensors)
    positions = np.tile(np.arange(x.shape[1]), len(x))
    rows, labels = ct.predictable(x.reshape(-1), positions)
    assert np.array_equal(labels["copied"], y.reshape(-1)[rows])
    assert np.array_equal(labels["token"], x.reshape(-1)[rows])
    assert labels["position"].min() == 32 and len(rows) == 7 * 31


def test_planted_features_are_assigned_to_their_label() -> None:
    rng = np.random.default_rng(0)
    n = 20000
    labels = {"copied": rng.integers(0, 40, n), "token": rng.integers(0, 40, n),
              "position": rng.integers(32, 63, n)}
    value = rng.random(40)
    columns = np.stack([
        value[labels["copied"]] + 0.05 * rng.random(n),  # follows the copied token
        value[labels["token"]] + 0.05 * rng.random(n),  # follows the current one
        rng.random(n),  # follows nothing
        np.zeros(n),  # never fires: not live
    ], axis=1)
    s = ct.shares(columns, labels)
    assert s == {"live": 3.0, "copied": 1 / 3, "token": 1 / 3, "position": 0.0}


def test_tokens_for_half_counts_tokens() -> None:
    label = np.repeat(np.arange(10), 100)
    one = (label == 3).astype(float)
    even = np.ones(1000)
    assert ct.tokens_for_half(one[:, None], label) == 1.0
    assert ct.tokens_for_half(even[:, None], label) == 5.0

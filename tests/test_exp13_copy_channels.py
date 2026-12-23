import torch

from src.experiments import exp13_copy_channels as exp


def test_split_forward_is_the_model_and_each_channel_matters() -> None:
    torch.manual_seed(0)
    model = exp.AttentionOnlyTransformer(256, 64, 2, 4, 64).eval()
    x = torch.randint(0, 256, (4, 63))
    with torch.no_grad():
        full = exp.split_logits(model, x, "QKVD")
        assert torch.allclose(full, model(x)[0], atol=1e-5)
        for channel in exp.CHANNELS:
            assert not torch.allclose(
                exp.split_logits(model, x, exp.CHANNELS.replace(channel, "")), full, atol=1e-4)


def test_labels_follow_the_frozen_rule() -> None:
    base = {"keep_Q": 0.0, "drop_Q": 1.0, "keep_KV": 0.0, "drop_K": 1.0, "drop_V": 1.0}
    assert exp.label(base) == "neither"
    assert exp.label({**base, "keep_Q": 0.95, "drop_Q": 0.2}) == "pointer"
    assert exp.label({**base, "keep_KV": 0.95, "drop_K": 0.1, "drop_V": 0.1}) == "relay"
    assert exp.label({**base, "keep_KV": 0.95, "drop_K": 0.1, "drop_V": 0.8}) == "neither"


def test_measure_reports_every_channel() -> None:
    row = exp.measure(exp.AttentionOnlyTransformer(256, 64, 2, 4, 64).eval(), n_sequences=8)
    assert row["gate_max_error"] < 1e-4
    assert {"keep_Q", "keep_KV", "drop_Q", "drop_K", "drop_V", "drop_D"} <= row.keys()

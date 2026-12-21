"""Checks for the ADR-0045 arithmetic and the replacement hook."""

import torch

from src.experiments.exp5_fidelity import ARCH, ce_with, loss_recovered, verdicts
from src.models.attention_only_transformer import AttentionOnlyTransformer


def test_loss_recovered_is_one_for_clean_and_zero_for_the_zeroed_stream() -> None:
    assert loss_recovered(0.5, 7.0, 0.5) == 1.0
    assert loss_recovered(0.5, 7.0, 7.0) == 0.0
    assert abs(loss_recovered(0.5, 7.0, 3.75) - 0.5) < 1e-9


def test_the_two_verdicts_are_independent() -> None:
    def row(sae: float, pca: float) -> dict[str, float]:
        return {"sae_loss_recovered": sae, "pca_loss_recovered": pca}

    assert verdicts([row(0.97, 0.9), row(0.96, 0.9), row(0.95, 0.99)]) == (True, True)
    assert verdicts([row(0.97, 0.9), row(0.94, 0.9), row(0.99, 0.99)]) == (False, True)


def test_replacing_the_stream_with_itself_changes_nothing_and_zeroing_it_hurts() -> None:
    torch.manual_seed(0)
    arch = {**ARCH, "vocab_size": 16, "max_seq_len": 8}
    model = AttentionOnlyTransformer(**arch).eval()
    ids = torch.randint(0, 16, (32, 8))
    data = torch.utils.data.TensorDataset(ids[:, :-1], ids[:, 1:])
    clean = ce_with(model, data, None)
    assert abs(ce_with(model, data, lambda h: h) - clean) < 1e-6
    assert abs(ce_with(model, data, torch.zeros_like) - clean) > 1e-6

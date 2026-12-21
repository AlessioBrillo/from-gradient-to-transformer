"""Checks for the ADR-0047 verdict arithmetic."""

from src.experiments.exp6_memorization import STEPS, seed_row, verdict


def _curve(train_final: float, val_final: float) -> dict[int, tuple[float, float]]:
    return {s: (train_final if s == STEPS[-1] else 0.1, val_final) for s in STEPS}


def test_a_seed_memorizes_at_ninety_percent_training_accuracy() -> None:
    assert seed_row(_curve(0.95, 0.2), 0.2)["memorizes"] == 1.0
    assert seed_row(_curve(0.85, 0.2), 0.2)["memorizes"] == 0.0


def test_the_gate_compares_validation_accuracy_with_the_recorded_one() -> None:
    assert seed_row(_curve(0.95, 0.2), 0.205)["gate_ok"] == 1.0
    assert seed_row(_curve(0.95, 0.2), 0.25)["gate_ok"] == 0.0


def test_the_verdict_needs_two_of_three_and_a_passing_gate() -> None:
    def row(train: float, recorded: float = 0.2) -> dict[str, float]:
        return seed_row(_curve(train, 0.2), recorded)

    assert verdict([row(0.95), row(0.95), row(0.3)]) == "PASS"
    assert verdict([row(0.95), row(0.3), row(0.3)]) == "FAIL"
    assert verdict([row(0.95), row(0.95), row(0.95, recorded=0.5)]) == "INVALID"


def test_a_tiny_run_passes_its_gate_and_writes_the_record(tmp_path, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """Two fake checkpoints per seed; the recorded accuracy is the measured one."""
    import json

    import torch
    import yaml

    from src.experiments import exp6_memorization as em
    from src.experiments.exp6_capstone import make_modular_addition_data
    from src.models.decoder_only_transformer import DecoderOnlyTransformer

    cfg = {"model": {"d_model": 16, "n_layers": 1, "n_heads": 2, "d_mlp": 32, "dropout": 0.0,
                     "rotary_base": 10000, "rmsnorm_eps": 1e-5},
           "task": {"induction": {"vocab_size": 20, "seq_len": 8},
                    "modular": {"modulus": 13, "train_fraction": 0.3}}}
    model_args = {"vocab_size": 20 + 13 + 10, **{k: v for k, v in cfg["model"].items()}}
    ckpts, recorded = tmp_path / "ckpt", []
    ckpts.mkdir()
    for seed in em.SEEDS:
        for step in (1, 2):
            torch.manual_seed(seed * 10 + step)
            model = DecoderOnlyTransformer(**model_args)
            name = f"exp6_capstone_seed{seed}_step{step}.pt"
            torch.save({"model": model.state_dict()}, ckpts / name)
        _, val = make_modular_addition_data(13, 0.3, 8, seed=seed)
        model.eval()
        recorded.append({"final_modular_acc": em.accuracy(model, val.tensors[0], val.tensors[2])})
    (tmp_path / "cfg.yaml").write_text(yaml.safe_dump(cfg), encoding="utf-8")
    record = json.dumps({"seeds": [0, 1, 2], "per_seed_metrics": recorded})
    (tmp_path / "rec.json").write_text(record, encoding="utf-8")
    monkeypatch.setattr(em, "STEPS", (1, 2))
    monkeypatch.setattr(em, "CKPT", ckpts)
    monkeypatch.setattr(em, "CONFIG", tmp_path / "cfg.yaml")
    monkeypatch.setattr(em, "RECORDED", tmp_path / "rec.json")
    monkeypatch.chdir(tmp_path)
    (tmp_path / "results").mkdir()
    (tmp_path / "portfolio" / "figures").mkdir(parents=True)
    assert em.main() == 0
    assert (tmp_path / "results" / "capstone_memorization.json").is_file()
    recorded[0]["final_modular_acc"] += 0.5  # an instrument that disagrees with the record
    record = json.dumps({"seeds": [0, 1, 2], "per_seed_metrics": recorded})
    (tmp_path / "rec.json").write_text(record, encoding="utf-8")
    assert em.main() == 1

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

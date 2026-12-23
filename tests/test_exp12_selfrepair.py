"""Checks for the ADR-0046 statistic and control draw."""

from src.experiments.exp7_gpt2_small import NAME_MOVERS
from src.experiments.exp11_gpt2_l9h6 import NAMED_RECEIVERS
from src.experiments.exp12_selfrepair import control_heads, share, signed_share, verdict


def test_the_share_is_one_when_the_network_hides_all_of_the_direct_effect() -> None:
    assert share([2.0, 1.0], [0.0, 0.0]) == 1.0
    assert share([2.0, 1.0], [2.0, 1.0]) == 0.0
    assert share([2.0], [-1.0]) == 1.5  # an effect that flips sign is more than hidden


def test_the_verdict_needs_both_the_level_and_the_margin() -> None:
    assert verdict(0.6, 0.2)
    assert not verdict(0.6, 0.4)  # controls compensate too
    assert not verdict(0.4, 0.0)  # not enough compensation


def test_the_controls_are_twelve_unnamed_heads_and_do_not_change() -> None:
    controls = control_heads()
    assert len(controls) == len(set(controls)) == 12
    assert not set(controls) & (set(NAME_MOVERS) | set(NAMED_RECEIVERS))
    assert controls == control_heads()


def test_the_signed_share_reads_a_negative_direct_effect_correctly() -> None:
    # ADR-0046's share gave -0.85 here: it assumed a positive direct effect.
    assert signed_share([-2.0], [-1.0]) == 0.5  # half of it survives
    assert signed_share([-2.0], [0.0]) == 1.0
    assert signed_share([-2.0], [-2.0]) == 0.0
    assert signed_share([-2.0], [1.0]) == 1.5  # it flips sign
    assert signed_share([2.0], [1.0]) == share([2.0], [1.0])  # agrees where both are right

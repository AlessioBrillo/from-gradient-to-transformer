"""ADR-0049 measure: planted columns, so the instrument is tested before it is trusted."""

import numpy as np

from src.experiments.exp5_features import adjusted_eta2, explained_fraction, verdicts


def _labels(n: int = 4000, k: int = 20) -> np.ndarray:
    return np.random.default_rng(0).integers(0, k, n)


def test_a_column_that_is_a_function_of_the_label_scores_one() -> None:
    lab = _labels()
    assert adjusted_eta2(lab.astype(float) * 2.0, lab) > 0.99


def test_noise_scores_about_zero_even_with_many_groups() -> None:
    lab = _labels(k=500)
    noise = np.random.default_rng(1).normal(size=len(lab))
    assert abs(adjusted_eta2(noise, lab)) < 0.1


def test_a_flat_column_is_zero_and_dead_columns_are_not_counted() -> None:
    lab = _labels()
    noise = np.random.default_rng(2).normal(size=len(lab))
    cols = np.stack([lab * 1.0, np.zeros(len(lab)), noise], 1)
    assert explained_fraction(cols, lab, np.zeros_like(lab)) == (1, 2)


def test_the_verdicts_need_the_level_everywhere_and_a_pca_win_on_two() -> None:
    ok = {"s_sae": 0.6, "s_pca": 0.2}
    assert verdicts([ok, ok, ok]) == (True, True)
    assert verdicts([ok, ok, {"s_sae": 0.4, "s_pca": 0.5}]) == (False, True)
    worse = {"s_sae": 0.6, "s_pca": 0.7}
    assert verdicts([ok, worse, worse]) == (True, False)

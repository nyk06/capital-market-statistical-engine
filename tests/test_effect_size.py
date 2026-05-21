import pandas as pd

from app.statistics.effect_size import cliffs_delta, cohen_d, odds_ratio


def test_cohen_d_one_sample():
    assert cohen_d(pd.Series([1, 2, 3]), mu=2) == 0


def test_cliffs_delta_direction():
    assert cliffs_delta(pd.Series([3, 4]), pd.Series([1, 2])) == 1


def test_odds_ratio_zero_safe():
    assert odds_ratio(0, 1, 2, 3) > 0

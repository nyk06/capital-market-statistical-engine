import pandas as pd
import pytest

from app.statistics.effect_size import (
    cliffs_delta,
    cohen_d,
    odds_ratio,
    paired_cohen_d,
    rank_biserial,
)


def test_cohen_d_one_sample():
    assert cohen_d(pd.Series([1, 2, 3]), mu=2) == 0


def test_cliffs_delta_direction():
    assert cliffs_delta(pd.Series([3, 4]), pd.Series([1, 2])) == 1


def test_odds_ratio_zero_safe():
    assert odds_ratio(0, 1, 2, 3) > 0


def test_paired_cohen_d_nonzero():
    x = pd.Series([10, 12, 11, 13])
    y = pd.Series([9, 10, 10, 12])
    assert paired_cohen_d(x, y) > 0


def test_paired_cohen_d_requires_equal_length():
    with pytest.raises(ValueError):
        paired_cohen_d(pd.Series([1, 2]), pd.Series([1]))


def test_rank_biserial_matches_cliffs_delta():
    x = pd.Series([3, 4])
    y = pd.Series([1, 2])
    assert rank_biserial(x, y) == cliffs_delta(x, y)

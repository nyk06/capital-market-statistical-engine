import pandas as pd
import pytest

from app.statistics.bootstrap import bootstrap_ci


def test_bootstrap_ci_bounds_are_ordered():
    low, high = bootstrap_ci(pd.Series([1, 2, 3, 4, 5]), statistic="mean", confidence=0.95, n_boot=300, seed=7)
    assert low <= high
    assert low <= 3.0 <= high


def test_bootstrap_invalid_confidence_raises():
    with pytest.raises(ValueError):
        bootstrap_ci(pd.Series([1, 2, 3]), confidence=1.0, n_boot=300)


def test_bootstrap_invalid_n_boot_raises():
    with pytest.raises(ValueError):
        bootstrap_ci(pd.Series([1, 2, 3]), confidence=0.95, n_boot=10)

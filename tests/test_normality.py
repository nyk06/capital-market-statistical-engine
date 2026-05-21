import pandas as pd

from app.statistics.normality import normality_diagnostics


def test_small_sample_warning_present():
    report = normality_diagnostics(pd.Series([1.0, 1.2, 0.9, 1.1, 1.0]))
    assert any("small sample" in warning for warning in report.warnings)


def test_skew_or_fat_tailed_triggers_robust_warning():
    series = pd.Series([0.0] * 100 + [50.0, 60.0, 80.0])
    report = normality_diagnostics(series)
    assert any("robust/nonparametric" in warning for warning in report.warnings)

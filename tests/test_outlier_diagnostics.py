import pandas as pd

from app.statistics.normality import normality_diagnostics
from app.statistics.outliers import outlier_diagnostics
from app.statistics.recommendation import recommend_method_family


def test_iqr_and_mad_outliers_detect_extremes():
    report = outlier_diagnostics(pd.Series([10, 10, 11, 10, 9, 10, 200]))
    assert report.iqr_outlier_count >= 1
    assert report.mad_outlier_count >= 1


def test_mad_handles_low_variance_without_crash():
    report = outlier_diagnostics(pd.Series([5, 5, 5, 5, 5]))
    assert report.mad_outlier_count == 0
    assert report.mad_outlier_rate == 0.0


def test_recommendation_prefers_robust_when_signals_present():
    series = pd.Series([0.0] * 80 + [30.0, 40.0, 50.0])
    normality = normality_diagnostics(series)
    outliers = outlier_diagnostics(series)
    rec = recommend_method_family(normality, outliers)
    assert rec.label in {"prefer_robust_nonparametric", "parametric_ok"}
    if normality.normality_rejected or outliers.iqr_outlier_rate >= 0.05 or outliers.mad_outlier_rate >= 0.05:
        assert rec.label == "prefer_robust_nonparametric"

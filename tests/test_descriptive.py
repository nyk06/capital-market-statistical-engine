import pandas as pd

from app.schemas import OutcomeType, VariableScale
from app.statistics.descriptive import (
    classify_variable_kind,
    classify_variable_scale,
    median_absolute_deviation,
    recommended_graph,
    summarize_categorical,
    summarize_numeric,
)


def test_numeric_summary_iqr_and_mad():
    summary = summarize_numeric(pd.Series([1, 2, 3, 4, 100]))
    assert summary.n == 5
    assert summary.median == 3
    assert summary.iqr > 0
    assert median_absolute_deviation(pd.Series([1, 2, 3])) == 1


def test_recommended_graph():
    assert recommended_graph("continuous") == "histogram_with_density"


def test_classify_variable_scale_and_kind():
    numeric = pd.Series([10.0, 11.5, 13.2])
    binary = pd.Series([0, 1, 0, 1])
    categorical = pd.Series(["tech", "finance", "tech"])
    assert classify_variable_scale(numeric) == VariableScale.ratio
    assert classify_variable_kind(numeric) == OutcomeType.continuous
    assert classify_variable_kind(binary) == OutcomeType.binary
    assert classify_variable_kind(categorical) == OutcomeType.categorical
    assert classify_variable_kind(pd.Series([1, 2, 3]), time_to_event=True) == OutcomeType.time_to_event


def test_numeric_summary_missing_and_skew_warning():
    summary = summarize_numeric(pd.Series([1, None, 2, 3, 1000]))
    assert summary.missing == 1
    assert summary.n == 4
    assert any("skewness" in warning for warning in summary.warnings)


def test_categorical_summary_frequencies_with_missing():
    summary = summarize_categorical(pd.Series(["A", "B", "A", None]))
    assert int(summary.loc["A", "frequency"]) == 2
    assert int(summary.loc["<MISSING>", "frequency"]) == 1
    assert float(summary.loc["A", "relative_frequency"]) == 0.5

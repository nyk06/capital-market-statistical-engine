import pandas as pd

from app.events.event_study import run_event_study


def make_prices(periods: int = 50) -> pd.DataFrame:
    return pd.DataFrame({
        "date": pd.date_range("2025-01-01", periods=50, freq="D"),
        "open": range(50, 100),
        "high": range(51, 101),
        "low": range(49, 99),
        "close": range(50, 100),
        "volume": [1000] * 50,
    })


def test_event_study_basic():
    df = make_prices()
    report = run_event_study("TEST", df, "2025-01-25")
    assert report.post_event_return is not None
    assert report.sample_size == 50
    assert report.pre_event_drift == report.pre_event_return
    assert report.post_event_drift == report.post_event_return
    assert report.limitations


def test_event_study_benchmark_adjusted_returns():
    df = make_prices()
    benchmark = make_prices()
    benchmark["close"] = range(100, 150)
    report = run_event_study("TEST", df, "2025-01-25", benchmark_prices=benchmark, pre_window=10, post_window=10)
    assert report.abnormal_event_return is not None
    assert report.abnormal_post_return is not None


def test_event_study_abnormal_volume():
    df = make_prices()
    df.loc[df["date"] == pd.Timestamp("2025-01-25"), "volume"] = 2000
    report = run_event_study("TEST", df, "2025-01-25", pre_window=10)
    assert report.abnormal_volume == 1.0


def test_event_study_incomplete_window_warning():
    df = make_prices()
    report = run_event_study("TEST", df, "2025-01-03", pre_window=10, post_window=10)
    assert "incomplete pre-event window" in report.warnings


def test_event_study_missing_event_date_warning():
    df = make_prices()
    report = run_event_study("TEST", df, "2026-01-01")
    assert report.post_event_return is None
    assert "event date not present in price data" in report.warnings


def test_event_study_missing_data_warning():
    df = make_prices()
    df.loc[3, "close"] = None
    report = run_event_study("TEST", df, "2025-01-25")
    assert report.missing_values > 0
    assert any("missing values" in warning for warning in report.warnings)

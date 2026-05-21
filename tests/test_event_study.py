import pandas as pd

from app.events.event_study import run_event_study


def test_event_study_basic():
    df = pd.DataFrame({
        "date": pd.date_range("2025-01-01", periods=50, freq="D"),
        "open": range(50, 100),
        "high": range(51, 101),
        "low": range(49, 99),
        "close": range(50, 100),
        "volume": [1000] * 50,
    })
    report = run_event_study("TEST", df, "2025-01-25")
    assert report.post_event_return is not None

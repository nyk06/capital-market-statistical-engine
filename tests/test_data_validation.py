import pandas as pd
import pytest

from app.data.validation import normalize_ohlcv_frame, validate_ohlcv_frame


def test_ohlcv_validation_flags_duplicate_dates():
    df = normalize_ohlcv_frame(pd.DataFrame([
        {"date": "2025-01-01", "open": 10, "high": 11, "low": 9, "close": 10, "volume": 100},
        {"date": "2025-01-01", "open": 10, "high": 11, "low": 9, "close": 10, "volume": 100},
    ]))
    report = validate_ohlcv_frame(df)
    assert any("duplicate" in issue for issue in report.issues)


def test_missing_columns_raise():
    with pytest.raises(ValueError):
        normalize_ohlcv_frame(pd.DataFrame([{"date": "2025-01-01"}]))


def test_non_positive_volume_is_flagged():
    df = normalize_ohlcv_frame(pd.DataFrame([
        {
            "date": "2025-01-01",
            "open": 10,
            "high": 11,
            "low": 9,
            "close": 10,
            "volume": 0,
            "is_corporate_action_adjusted": True,
        },
    ]))
    report = validate_ohlcv_frame(df)
    assert any("non-positive volume" in issue for issue in report.issues)


def test_non_monotonic_input_timestamps_are_flagged():
    df = normalize_ohlcv_frame(pd.DataFrame([
        {
            "date": "2025-01-02",
            "open": 10,
            "high": 11,
            "low": 9,
            "close": 10,
            "volume": 100,
            "is_corporate_action_adjusted": True,
        },
        {
            "date": "2025-01-01",
            "open": 9,
            "high": 10,
            "low": 8,
            "close": 9,
            "volume": 100,
            "is_corporate_action_adjusted": True,
        },
    ]))
    report = validate_ohlcv_frame(df)
    assert any("non-monotonic timestamps" in issue for issue in report.issues)


def test_corporate_action_flag_missing_is_flagged():
    df = normalize_ohlcv_frame(pd.DataFrame([
        {"date": "2025-01-01", "open": 10, "high": 11, "low": 9, "close": 10, "volume": 100},
        {"date": "2025-01-02", "open": 10, "high": 11, "low": 9, "close": 10, "volume": 100},
    ]))
    report = validate_ohlcv_frame(df)
    assert any("corporate-action adjustment flag missing" in issue for issue in report.issues)
    assert report.corporate_action_adjustment_flag == "missing"


def test_corporate_action_flag_false_is_flagged():
    df = normalize_ohlcv_frame(pd.DataFrame([
        {
            "date": "2025-01-01",
            "open": 10,
            "high": 11,
            "low": 9,
            "close": 10,
            "volume": 100,
            "is_corporate_action_adjusted": False,
        },
        {
            "date": "2025-01-02",
            "open": 10,
            "high": 11,
            "low": 9,
            "close": 10,
            "volume": 100,
            "is_corporate_action_adjusted": False,
        },
    ]))
    report = validate_ohlcv_frame(df)
    assert any("unadjusted corporate-action rows detected" in issue for issue in report.issues)
    assert report.corporate_action_adjustment_flag == "unadjusted_present"

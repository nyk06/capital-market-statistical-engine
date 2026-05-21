import pytest

from app.schemas import EventRecord, SignalRecord


def test_signal_record_accepts_valid_payload():
    rec = SignalRecord(
        timestamp="2025-01-01T09:30:00Z",
        signal_name="momentum_20d",
        value=1.25,
        source="model_v2",
        confidence=0.8,
    )
    assert rec.signal_name == "momentum_20d"


def test_signal_record_rejects_invalid_confidence():
    with pytest.raises(ValueError):
        SignalRecord(
            timestamp="2025-01-01T09:30:00Z",
            signal_name="momentum_20d",
            value=1.25,
            source="model_v2",
            confidence=1.5,
        )


def test_event_record_accepts_optional_fields():
    rec = EventRecord(
        event_date="2025-03-15",
        event_type="earnings",
        severity="high",
        source="issuer_calendar",
        notes="scheduled earnings release",
    )
    assert rec.event_type == "earnings"

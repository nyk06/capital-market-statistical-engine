from app.schemas import MethodRequest, OutcomeType
from app.statistics.method_router import select_method


def test_continuous_independent_normal_uses_welch():
    req = MethodRequest(
        research_question="Do signal stocks outperform controls?",
        outcome_type=OutcomeType.continuous,
        groups=2,
        paired=False,
        normality_assumed=True,
        sample_size=100,
    )
    res = select_method(req)
    assert "Welch" in res.recommended_primary_method


def test_time_to_event_uses_kaplan_meier():
    req = MethodRequest(
        research_question="How long until target is reached?",
        outcome_type=OutcomeType.time_to_event,
        groups=2,
        sample_size=50,
    )
    res = select_method(req)
    assert "Kaplan" in res.recommended_primary_method


def test_small_sample_warning():
    req = MethodRequest(
        research_question="Small sample",
        outcome_type=OutcomeType.continuous,
        groups=1,
        normality_assumed=True,
        sample_size=9,
    )
    res = select_method(req)
    assert res.warnings

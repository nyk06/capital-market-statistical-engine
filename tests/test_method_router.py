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


def test_continuous_one_sample_non_normal_warns():
    req = MethodRequest(
        research_question="One sample non-normal",
        outcome_type=OutcomeType.continuous,
        groups=1,
        normality_assumed=False,
        sample_size=40,
    )
    res = select_method(req)
    assert "Wilcoxon" in res.recommended_primary_method or "sign test" in res.recommended_primary_method
    assert any("non-normality" in warning for warning in res.warnings)


def test_continuous_paired_normal_uses_paired_t():
    req = MethodRequest(
        research_question="Before/after",
        outcome_type=OutcomeType.continuous,
        groups=2,
        paired=True,
        normality_assumed=True,
        sample_size=60,
    )
    res = select_method(req)
    assert "paired t-test" in res.recommended_primary_method


def test_continuous_multiple_groups_non_normal_uses_kruskal():
    req = MethodRequest(
        research_question="Many groups",
        outcome_type=OutcomeType.continuous,
        groups=4,
        normality_assumed=False,
        sample_size=120,
    )
    res = select_method(req)
    assert "Kruskal-Wallis" in res.recommended_primary_method


def test_binary_outcome_route():
    req = MethodRequest(
        research_question="Binary target",
        outcome_type=OutcomeType.binary,
        groups=2,
        sample_size=80,
    )
    res = select_method(req)
    assert "binomial test" in res.recommended_primary_method
    assert "odds ratio" in res.effect_size_recommendation


def test_categorical_outcome_route():
    req = MethodRequest(
        research_question="Category association",
        outcome_type=OutcomeType.categorical,
        groups=2,
        sample_size=80,
    )
    res = select_method(req)
    assert "chi-square" in res.recommended_primary_method

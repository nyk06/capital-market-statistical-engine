from app.decision.scoring import score_signal
from app.decision.state_machine import can_transition
from app.schemas import DecisionState, ScoreSignalRequest

HARD_NO_GO_FLAGS = [
    "insufficient_data",
    "low_liquidity",
    "excessive_drawdown",
    "missing_benchmark",
    "event_risk_unknown",
    "dilution_risk_unknown",
    "failed_robustness",
]


def test_high_risk_prevents_buy_setup():
    res = score_signal(ScoreSignalRequest(evidence=95, robustness=90, risk=95, actionability=20))
    assert res.decision != DecisionState.buy_setup


def test_hard_no_go_rejects():
    res = score_signal(ScoreSignalRequest(evidence=90, robustness=90, risk=10, actionability=90, no_go_flags=["low_liquidity"]))
    assert res.decision == DecisionState.reject
    assert res.no_go_triggered is True
    assert res.decision_reasons


def test_state_transition():
    assert can_transition(DecisionState.watch, DecisionState.setup_forming)
    assert not can_transition(DecisionState.reject, DecisionState.buy_setup)


def test_each_hard_no_go_flag_rejects():
    for flag in HARD_NO_GO_FLAGS:
        res = score_signal(
            ScoreSignalRequest(
                evidence=95,
                robustness=95,
                risk=10,
                actionability=95,
                no_go_flags=[flag],
            )
        )
        assert res.decision == DecisionState.reject
        assert res.no_go_triggered is True
        assert flag in res.no_go_flags


def test_data_gaps_do_not_become_buy_setup():
    res = score_signal(
        ScoreSignalRequest(
            evidence=95,
            robustness=95,
            risk=10,
            actionability=95,
            data_gaps=["missing benchmark"],
        )
    )
    assert res.decision == DecisionState.data_gap
    assert "data_gaps_present" in res.no_go_flags
    assert res.no_go_triggered is False


def test_setup_forming_for_strong_but_incomplete_setup():
    res = score_signal(ScoreSignalRequest(evidence=80, robustness=55, risk=40, actionability=55))
    assert res.decision == DecisionState.setup_forming


def test_clean_high_quality_setup_can_buy_setup_conditionally():
    res = score_signal(ScoreSignalRequest(evidence=90, robustness=90, risk=20, actionability=90))
    assert res.decision == DecisionState.buy_setup
    assert res.no_go_triggered is False
    assert res.score_weights["evidence"] == 0.30
    assert res.decision_reasons


def test_all_state_machine_sources_are_known():
    for state in DecisionState:
        assert isinstance(can_transition(state, DecisionState.reject), bool)

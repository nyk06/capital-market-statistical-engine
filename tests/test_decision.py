from app.decision.scoring import score_signal
from app.decision.state_machine import can_transition
from app.schemas import DecisionState, ScoreSignalRequest


def test_high_risk_prevents_buy_setup():
    res = score_signal(ScoreSignalRequest(evidence=90, robustness=90, risk=90, actionability=90))
    assert res.decision != DecisionState.buy_setup


def test_hard_no_go_rejects():
    res = score_signal(ScoreSignalRequest(evidence=90, robustness=90, risk=10, actionability=90, no_go_flags=["low_liquidity"]))
    assert res.decision == DecisionState.reject


def test_state_transition():
    assert can_transition(DecisionState.watch, DecisionState.setup_forming)
    assert not can_transition(DecisionState.reject, DecisionState.buy_setup)

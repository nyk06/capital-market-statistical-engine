from app.decision.no_go import evaluate_no_go
from app.schemas import DecisionState, ScoreSignalRequest, ScoreSignalResponse

SCORE_WEIGHTS = {
    "evidence": 0.30,
    "robustness": 0.25,
    "actionability": 0.20,
    "inverse_risk": 0.25,
}


def score_signal(req: ScoreSignalRequest) -> ScoreSignalResponse:
    no_go_eval = evaluate_no_go(req.no_go_flags, req.data_gaps)
    reasons = list(no_go_eval.reasons)
    composite = (
        SCORE_WEIGHTS["evidence"] * req.evidence
        + SCORE_WEIGHTS["robustness"] * req.robustness
        + SCORE_WEIGHTS["actionability"] * req.actionability
        + SCORE_WEIGHTS["inverse_risk"] * (100 - req.risk)
    )

    if no_go_eval.triggered:
        decision = DecisionState.reject
        interpretation = "Hard no-go rule triggered. Reject as a research-only conditional decision."
    elif req.data_gaps:
        decision = DecisionState.data_gap
        interpretation = "Insufficient data for a defensible decision."
        reasons.append("data gaps prevent a defensible setup classification")
    elif req.evidence >= 70 and req.robustness >= 60 and req.risk <= 55 and req.actionability >= 70:
        decision = DecisionState.buy_setup
        interpretation = "Evidence and actionability are sufficient, risk is acceptable. Conditional setup only."
        reasons.append("high evidence, adequate robustness, acceptable risk, and high actionability")
    elif req.evidence >= 70 and req.risk <= 70 and (req.robustness >= 50 or req.actionability >= 50):
        decision = DecisionState.setup_forming
        interpretation = "Evidence is constructive, but robustness or actionability is not yet sufficient."
        reasons.append("strong evidence but setup is not fully actionable or robust")
    elif req.evidence >= 50 and req.risk <= 80:
        decision = DecisionState.watch
        interpretation = "Evidence exists, but conditions are insufficient for a buy setup."
        reasons.append("moderate evidence with acceptable watch-level risk")
    else:
        decision = DecisionState.reject
        interpretation = "Signal lacks sufficient evidence or tradability."
        reasons.append("insufficient evidence, robustness, or tradability")

    return ScoreSignalResponse(
        decision=decision,
        composite_score=round(float(composite), 2),
        component_scores={
            "evidence": req.evidence,
            "robustness": req.robustness,
            "risk": req.risk,
            "actionability": req.actionability,
        },
        no_go_flags=no_go_eval.flags,
        no_go_triggered=no_go_eval.triggered,
        score_weights=SCORE_WEIGHTS,
        decision_reasons=reasons,
        interpretation=interpretation,
        data_gaps=req.data_gaps,
    )

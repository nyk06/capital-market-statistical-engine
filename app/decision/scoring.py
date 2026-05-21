from app.schemas import DecisionState, ScoreSignalRequest, ScoreSignalResponse


def score_signal(req: ScoreSignalRequest) -> ScoreSignalResponse:
    no_go = list(req.no_go_flags)
    if req.data_gaps:
        no_go.append("data_gaps_present")
    composite = (
        0.30 * req.evidence
        + 0.25 * req.robustness
        + 0.20 * req.actionability
        + 0.25 * (100 - req.risk)
    )

    if no_go and any(flag in {"insufficient_data", "low_liquidity", "failed_robustness", "no_invalidation"} for flag in no_go):
        decision = DecisionState.reject
        interpretation = "Hard no-go rule triggered. Reject despite component scores."
    elif req.evidence >= 70 and req.robustness >= 60 and req.risk <= 55 and req.actionability >= 70:
        decision = DecisionState.buy_setup
        interpretation = "Evidence and actionability are sufficient, risk is acceptable. Conditional setup only."
    elif req.evidence >= 50 and req.risk <= 80:
        decision = DecisionState.watch
        interpretation = "Evidence exists, but conditions are insufficient for a buy setup."
    elif req.data_gaps:
        decision = DecisionState.data_gap
        interpretation = "Insufficient data for a defensible decision."
    else:
        decision = DecisionState.reject
        interpretation = "Signal lacks sufficient evidence or tradability."

    return ScoreSignalResponse(
        decision=decision,
        composite_score=round(float(composite), 2),
        component_scores={
            "evidence": req.evidence,
            "robustness": req.robustness,
            "risk": req.risk,
            "actionability": req.actionability,
        },
        no_go_flags=no_go,
        interpretation=interpretation,
        data_gaps=req.data_gaps,
    )

from app.schemas import DecisionState

ALLOWED_TRANSITIONS: dict[DecisionState, set[DecisionState]] = {
    DecisionState.data_gap: {DecisionState.watch, DecisionState.reject},
    DecisionState.reject: {DecisionState.watch, DecisionState.data_gap},
    DecisionState.watch: {DecisionState.setup_forming, DecisionState.reject, DecisionState.data_gap},
    DecisionState.setup_forming: {DecisionState.buy_setup, DecisionState.watch, DecisionState.reject},
    DecisionState.buy_setup: {DecisionState.hold, DecisionState.reduce, DecisionState.exit_candidate},
    DecisionState.hold: {DecisionState.reduce, DecisionState.exit_candidate, DecisionState.watch},
    DecisionState.reduce: {DecisionState.hold, DecisionState.exit_candidate},
    DecisionState.exit_candidate: {DecisionState.reject, DecisionState.watch},
    DecisionState.research_only: {DecisionState.data_gap, DecisionState.watch, DecisionState.reject},
}


def can_transition(current: DecisionState, new: DecisionState) -> bool:
    return new in ALLOWED_TRANSITIONS.get(current, set())

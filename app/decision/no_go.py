from __future__ import annotations

from dataclasses import dataclass

HARD_NO_GO_FLAGS = {
    "insufficient_data",
    "low_liquidity",
    "excessive_drawdown",
    "missing_benchmark",
    "event_risk_unknown",
    "dilution_risk_unknown",
    "failed_robustness",
}


@dataclass(frozen=True)
class NoGoEvaluation:
    flags: list[str]
    triggered: bool
    reasons: list[str]


def evaluate_no_go(no_go_flags: list[str], data_gaps: list[str]) -> NoGoEvaluation:
    flags = list(dict.fromkeys(no_go_flags))
    reasons: list[str] = []
    if data_gaps and "data_gaps_present" not in flags:
        flags.append("data_gaps_present")
    for flag in flags:
        if flag in HARD_NO_GO_FLAGS:
            reasons.append(f"hard no-go triggered: {flag}")
    if data_gaps:
        reasons.append("data gaps present; decision must remain conditional")
    triggered = any(flag in HARD_NO_GO_FLAGS for flag in flags)
    return NoGoEvaluation(flags=flags, triggered=triggered, reasons=reasons)

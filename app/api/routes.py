import math
from enum import Enum
from typing import Any

import pandas as pd
from fastapi import APIRouter, Depends

from app.core.auth import require_api_key
from app.core.config import settings
from app.core.observability import decision_trace, log_analysis_event, model_card
from app.core.safety import assert_research_only
from app.data.validation import ohlcv_rows_to_frame, validate_ohlcv_frame
from app.decision.scoring import score_signal
from app.events.event_study import run_event_study
from app.features.regime import classify_simple_regime
from app.features.returns import simple_returns
from app.risk.metrics import (
    annualized_sharpe,
    historical_cvar,
    historical_var,
    max_drawdown,
    ulcer_index,
)
from app.risk.portfolio import herfindahl_index, position_weights, sector_weights
from app.schemas import (
    AnalysisResponse,
    BaseResponse,
    DatasetDescriptionRequest,
    DatasetDescriptionResponse,
    DecisionState,
    EventStudyRequest,
    HealthResponse,
    MethodRequest,
    MethodResponse,
    OhlcvAnalysisRequest,
    PortfolioRequest,
    ReadyResponse,
    ScoreSignalRequest,
    ScoreSignalResponse,
)
from app.statistics.descriptive import (
    classify_variable_kind,
    classify_variable_scale,
    summarize_numeric,
)
from app.statistics.method_router import select_method

router = APIRouter(prefix="/v1", tags=["v1"])


def _json_safe(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [_json_safe(item) for item in value]
    return value


def _governed_response(
    response: BaseResponse,
    *,
    endpoint: str,
    input_summary: dict[str, Any],
    methods: list[str],
    assumptions: list[str],
    limitations: list[str],
    model_name: str,
    model_purpose: str,
) -> BaseResponse:
    combined_limitations = list(dict.fromkeys([*response.limitations, *limitations]))
    trace = decision_trace(
        endpoint=endpoint,
        input_summary=input_summary,
        methods=methods,
        assumptions=assumptions,
        limitations=combined_limitations,
    )
    response.limitations = combined_limitations
    response.audit_trace = trace
    response.model_card = model_card(
        name=model_name,
        purpose=model_purpose,
        methods=methods,
        assumptions=assumptions,
        limitations=combined_limitations,
    )
    log_analysis_event(analysis_id=response.analysis_id, endpoint=endpoint, trace=trace)
    return response


@router.get("/health", response_model=HealthResponse, operation_id="v1_health")
def health() -> HealthResponse:
    return HealthResponse(
        api_version=settings.api_version,
        live_trading=settings.allow_live_trading,
        limitations=["research-only API; no broker execution is available"],
    )


@router.get("/ready", response_model=ReadyResponse, operation_id="v1_ready")
def ready() -> ReadyResponse:
    assert_research_only()
    return ReadyResponse(
        api_version=settings.api_version,
        limitations=["readiness confirms local research safeguards only"],
    )


@router.post(
    "/select_statistical_method",
    response_model=MethodResponse,
    operation_id="v1_select_statistical_method",
    dependencies=[Depends(require_api_key)],
)
def select_statistical_method(req: MethodRequest) -> MethodResponse:
    response = select_method(req)
    return _governed_response(
        response,
        endpoint="/v1/select_statistical_method",
        input_summary={
            "outcome_type": req.outcome_type.value,
            "groups": req.groups,
            "paired": req.paired,
            "sample_size": req.sample_size,
        },
        methods=["statistical method routing", "assumption checklist"],
        assumptions=["caller-supplied study design is accurate", "no raw observations supplied"],
        limitations=["method selection is advisory and requires analyst validation"],
        model_name="Statistical Method Router",
        model_purpose="Select research-appropriate statistical methods from typed study metadata.",
    )


@router.post(
    "/score_signal",
    response_model=ScoreSignalResponse,
    operation_id="v1_score_signal",
    dependencies=[Depends(require_api_key)],
)
def score_signal_endpoint(req: ScoreSignalRequest) -> ScoreSignalResponse:
    response = score_signal(req)
    return _governed_response(
        response,
        endpoint="/v1/score_signal",
        input_summary={
            "evidence": req.evidence,
            "robustness": req.robustness,
            "risk": req.risk,
            "actionability": req.actionability,
            "data_gap_count": len(req.data_gaps),
            "no_go_flag_count": len(req.no_go_flags),
        },
        methods=["weighted decision scoring", "no-go guardrails", "conditional state machine"],
        assumptions=["component scores are caller-supplied and prevalidated"],
        limitations=["research-only setup classification; no buy/sell instruction"],
        model_name="Decision Scoring Engine",
        model_purpose="Combine evidence, robustness, risk, and actionability into conditional research states.",
    )


@router.post(
    "/describe_dataset",
    response_model=DatasetDescriptionResponse,
    operation_id="v1_describe_dataset",
    dependencies=[Depends(require_api_key)],
)
def describe_dataset(req: DatasetDescriptionRequest) -> DatasetDescriptionResponse:
    if not req.rows:
        response = DatasetDescriptionResponse(
            observations=0,
            variables={},
            data_gaps=["no rows supplied"],
            limitations=["dataset description is based only on caller-supplied rows"],
        )
        return _governed_response(
            response,
            endpoint="/v1/describe_dataset",
            input_summary={"rows": 0, "columns": 0},
            methods=["dataset profiling"],
            assumptions=["caller-supplied rows represent the intended dataset"],
            limitations=["dataset description is based only on caller-supplied rows"],
            model_name="Dataset Description Engine",
            model_purpose="Profile supplied tabular data for research quality review.",
        )

    df = pd.DataFrame(req.rows)
    variables: dict[str, dict[str, object]] = {}
    warnings: list[str] = []
    data_gaps: list[str] = []
    for column in df.columns:
        series = df[column]
        kind = classify_variable_kind(series)
        scale = classify_variable_scale(series)
        missing = int(series.isna().sum())
        column_report: dict[str, object] = {
            "kind": kind.value,
            "scale": scale.value,
            "missing": missing,
            "non_missing": int(series.notna().sum()),
        }
        numeric = pd.to_numeric(series, errors="coerce")
        if numeric.notna().sum() > 0 and kind.value in {"continuous", "binary"}:
            summary = summarize_numeric(numeric)
            column_report["numeric_summary"] = _json_safe(summary.__dict__)
            warnings.extend(f"{column}: {warning}" for warning in summary.warnings)
        if missing:
            data_gaps.append(f"{column}: {missing} missing values")
        variables[str(column)] = column_report

    response = DatasetDescriptionResponse(
        observations=int(len(df)),
        variables=variables,
        warnings=warnings,
        data_gaps=data_gaps,
        limitations=["dataset description is based only on caller-supplied rows"],
    )
    return _governed_response(
        response,
        endpoint="/v1/describe_dataset",
        input_summary={"rows": int(len(df)), "columns": int(len(df.columns)), "column_names": list(map(str, df.columns))},
        methods=["dataset profiling", "variable classification", "numeric descriptive statistics"],
        assumptions=["caller-supplied rows represent the intended dataset"],
        limitations=["dataset description is based only on caller-supplied rows"],
        model_name="Dataset Description Engine",
        model_purpose="Profile supplied tabular data for research quality review.",
    )


@router.post(
    "/analyze_portfolio",
    response_model=AnalysisResponse,
    operation_id="v1_analyze_portfolio",
    dependencies=[Depends(require_api_key)],
)
def analyze_portfolio(req: PortfolioRequest) -> AnalysisResponse:
    weights = position_weights(req.positions)
    gaps = [] if weights else ["market values missing; cannot calculate concentration"]
    hhi = herfindahl_index(weights) if weights else None
    sectors = sector_weights(req.positions)
    risk = {"position_weights": weights, "herfindahl_index": hhi, "sector_weights": sectors}
    decision = DecisionState.data_gap if gaps else DecisionState.research_only
    response = AnalysisResponse(decision=decision, risk=risk, data_gaps=gaps)
    return _governed_response(
        response,
        endpoint="/v1/analyze_portfolio",
        input_summary={
            "position_count": len(req.positions),
            "base_currency": req.base_currency,
            "tickers": [position.ticker.upper() for position in req.positions],
        },
        methods=["position weighting", "Herfindahl concentration", "sector concentration"],
        assumptions=["market values are supplied by caller when concentration is required"],
        limitations=["portfolio analysis uses supplied positions only; no live pricing"],
        model_name="Portfolio Analysis Engine",
        model_purpose="Summarize supplied portfolio concentration and data gaps.",
    )


@router.post(
    "/analyze_ohlcv",
    response_model=AnalysisResponse,
    operation_id="v1_analyze_ohlcv",
    dependencies=[Depends(require_api_key)],
)
def analyze_ohlcv(req: OhlcvAnalysisRequest) -> AnalysisResponse:
    df = ohlcv_rows_to_frame(req.rows)
    quality = validate_ohlcv_frame(df)
    returns = simple_returns(df["close"]).dropna()
    summary = summarize_numeric(returns)
    risk = {}
    warnings = list(summary.warnings) + quality.issues
    gaps = []
    if len(df) < 30:
        gaps.append("fewer than 30 observations; inference is weak")
    if len(returns) > 0:
        risk = {
            "var_5pct": historical_var(returns, 0.05),
            "cvar_5pct": historical_cvar(returns, 0.05),
            "max_drawdown": max_drawdown(df["close"]),
            "ulcer_index": ulcer_index(df["close"]),
            "sharpe": annualized_sharpe(returns),
        }
    evidence = {
        "ticker": req.ticker.upper(),
        "data_quality": _json_safe(quality.__dict__),
        "return_summary": _json_safe(summary.__dict__),
        "regime": classify_simple_regime(df["close"]),
    }
    response = AnalysisResponse(
        decision=DecisionState.data_gap if gaps else DecisionState.research_only,
        evidence=evidence,
        risk=risk,
        warnings=warnings,
        data_gaps=gaps,
        limitations=["research-only; no external data provider connected"],
    )
    return _governed_response(
        response,
        endpoint="/v1/analyze_ohlcv",
        input_summary={"ticker": req.ticker.upper(), "rows": len(req.rows), "has_benchmark": bool(req.benchmark_rows)},
        methods=["OHLCV validation", "return summary", "historical risk metrics", "regime classification"],
        assumptions=["OHLCV rows are point-in-time correct and caller supplied"],
        limitations=["research-only; no external data provider connected"],
        model_name="OHLCV Analysis Engine",
        model_purpose="Evaluate supplied OHLCV data quality, return behavior, and basic risk diagnostics.",
    )


@router.post(
    "/event_study",
    response_model=AnalysisResponse,
    operation_id="v1_event_study",
    dependencies=[Depends(require_api_key)],
)
def event_study(req: EventStudyRequest) -> AnalysisResponse:
    prices = ohlcv_rows_to_frame(req.rows)
    benchmark = ohlcv_rows_to_frame(req.benchmark_rows) if req.benchmark_rows else None
    report = run_event_study(
        ticker=req.ticker.upper(),
        prices=prices,
        event_date=req.event_date,
        benchmark_prices=benchmark,
        pre_window=req.pre_window,
        post_window=req.post_window,
    )
    response = AnalysisResponse(
        decision=DecisionState.research_only,
        evidence={"event_study": _json_safe(report.__dict__)},
        warnings=report.warnings,
        limitations=["event study depends on supplied price data and event-date accuracy"],
    )
    return _governed_response(
        response,
        endpoint="/v1/event_study",
        input_summary={
            "ticker": req.ticker.upper(),
            "rows": len(req.rows),
            "has_benchmark": bool(req.benchmark_rows),
            "pre_window": req.pre_window,
            "post_window": req.post_window,
        },
        methods=["event-window extraction", "abnormal return calculation", "abnormal volume diagnostic"],
        assumptions=["event date is accurate", "supplied benchmark is appropriate when present"],
        limitations=["event study depends on supplied price data and event-date accuracy"],
        model_name="Event Study Engine",
        model_purpose="Estimate supplied event-window return and volume diagnostics for research review.",
    )

from fastapi import APIRouter

from app.core.config import settings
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
    DecisionState,
    EventStudyRequest,
    MethodRequest,
    OhlcvAnalysisRequest,
    PortfolioRequest,
    ScoreSignalRequest,
    ScoreSignalResponse,
)
from app.statistics.descriptive import summarize_numeric
from app.statistics.method_router import select_method

router = APIRouter(prefix="/v1")


@router.get("/health")
def health() -> dict[str, object]:
    return {"status": "ok", "api_version": settings.api_version, "live_trading": settings.allow_live_trading}


@router.get("/ready")
def ready() -> dict[str, object]:
    assert_research_only()
    return {"status": "ready", "research_only": True}


@router.post("/select_statistical_method")
def select_statistical_method(req: MethodRequest):
    return select_method(req)


@router.post("/score_signal", response_model=ScoreSignalResponse)
def score_signal_endpoint(req: ScoreSignalRequest):
    return score_signal(req)


@router.post("/analyze_portfolio", response_model=AnalysisResponse)
def analyze_portfolio(req: PortfolioRequest):
    weights = position_weights(req.positions)
    gaps = [] if weights else ["market values missing; cannot calculate concentration"]
    hhi = herfindahl_index(weights) if weights else None
    sectors = sector_weights(req.positions)
    risk = {"position_weights": weights, "herfindahl_index": hhi, "sector_weights": sectors}
    decision = DecisionState.data_gap if gaps else DecisionState.research_only
    return AnalysisResponse(decision=decision, risk=risk, data_gaps=gaps)


@router.post("/analyze_ohlcv", response_model=AnalysisResponse)
def analyze_ohlcv(req: OhlcvAnalysisRequest):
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
        "data_quality": quality.__dict__,
        "return_summary": summary.__dict__,
        "regime": classify_simple_regime(df["close"]),
    }
    return AnalysisResponse(
        decision=DecisionState.data_gap if gaps else DecisionState.research_only,
        evidence=evidence,
        risk=risk,
        warnings=warnings,
        data_gaps=gaps,
        limitations=["research-only; no external data provider connected"],
    )


@router.post("/event_study", response_model=AnalysisResponse)
def event_study(req: EventStudyRequest):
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
    return AnalysisResponse(
        decision=DecisionState.research_only,
        evidence={"event_study": report.__dict__},
        warnings=report.warnings,
        limitations=["event study depends on supplied price data and event-date accuracy"],
    )

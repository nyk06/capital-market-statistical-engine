from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator

from app.core.observability import CALCULATION_VERSION, new_analysis_id


class DecisionState(str, Enum):
    reject = "REJECT"
    watch = "WATCH"
    setup_forming = "SETUP_FORMING"
    buy_setup = "BUY_SETUP"
    hold = "HOLD"
    reduce = "REDUCE"
    exit_candidate = "EXIT_CANDIDATE"
    data_gap = "DATA_GAP"
    research_only = "RESEARCH_ONLY"


class OutcomeType(str, Enum):
    continuous = "continuous"
    binary = "binary"
    categorical = "categorical"
    time_to_event = "time_to_event"


class VariableScale(str, Enum):
    nominal = "nominal"
    ordinal = "ordinal"
    interval = "interval"
    ratio = "ratio"
    unknown = "unknown"


class DataQualityGrade(str, Enum):
    a = "A"
    b = "B"
    c = "C"
    d = "D"
    fail = "FAIL"


class BaseResponse(BaseModel):
    analysis_id: str = Field(default_factory=new_analysis_id)
    calculation_version: str = CALCULATION_VERSION
    api_version: str = "2.0.0"
    status: str = "ok"
    research_only: bool = True
    warnings: list[str] = Field(default_factory=list)
    data_gaps: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    next_steps: list[str] = Field(default_factory=list)
    audit_trace: dict[str, Any] = Field(default_factory=dict)
    model_card: dict[str, Any] = Field(default_factory=dict)


class HealthResponse(BaseResponse):
    live_trading: bool = False


class ReadyResponse(BaseResponse):
    status: str = "ready"


class OhlcvRow(BaseModel):
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: float
    as_of: Optional[str] = None
    is_corporate_action_adjusted: Optional[bool] = None

    @field_validator("open", "high", "low", "close")
    @classmethod
    def price_must_be_positive(cls, value: float) -> float:
        if value <= 0:
            raise ValueError("prices must be positive")
        return value

    @field_validator("volume")
    @classmethod
    def volume_must_be_nonnegative(cls, value: float) -> float:
        if value < 0:
            raise ValueError("volume must be non-negative")
        return value


class OhlcvAnalysisRequest(BaseModel):
    ticker: str
    rows: list[OhlcvRow]
    benchmark: Optional[str] = None
    benchmark_rows: Optional[list[OhlcvRow]] = None


class MethodRequest(BaseModel):
    research_question: str
    outcome_type: OutcomeType
    groups: Optional[int] = None
    paired: bool = False
    normality_assumed: Optional[bool] = None
    sample_size: Optional[int] = None


class MethodResponse(BaseResponse):
    recommended_primary_method: str
    robust_alternative: Optional[str] = None
    required_assumption_checks: list[str] = Field(default_factory=list)
    effect_size_recommendation: Optional[str] = None


class DatasetDescriptionRequest(BaseModel):
    rows: list[dict[str, Any]]


class DatasetDescriptionResponse(BaseResponse):
    observations: int
    variables: dict[str, dict[str, Any]]


class Position(BaseModel):
    ticker: str
    quantity: float
    cost_basis: Optional[float] = None
    market_value: Optional[float] = None
    currency: str = "USD"
    sector: Optional[str] = None


class PortfolioRequest(BaseModel):
    positions: list[Position]
    base_currency: str = "USD"


class ScoreSignalRequest(BaseModel):
    evidence: float = Field(ge=0, le=100)
    robustness: float = Field(ge=0, le=100)
    risk: float = Field(ge=0, le=100)
    actionability: float = Field(ge=0, le=100)
    data_gaps: list[str] = Field(default_factory=list)
    no_go_flags: list[str] = Field(default_factory=list)


class SignalRecord(BaseModel):
    timestamp: str
    signal_name: str
    value: float
    source: str
    confidence: Optional[float] = Field(default=None, ge=0.0, le=1.0)


class EventRecord(BaseModel):
    event_date: str
    event_type: str
    severity: Optional[str] = None
    source: Optional[str] = None
    notes: Optional[str] = None


class ScoreSignalResponse(BaseResponse):
    decision: DecisionState
    composite_score: float
    component_scores: dict[str, float]
    no_go_flags: list[str] = Field(default_factory=list)
    no_go_triggered: bool = False
    score_weights: dict[str, float] = Field(default_factory=dict)
    decision_reasons: list[str] = Field(default_factory=list)
    interpretation: str


class EventStudyRequest(BaseModel):
    ticker: str
    event_date: str
    rows: list[OhlcvRow]
    benchmark_rows: Optional[list[OhlcvRow]] = None
    pre_window: int = 20
    post_window: int = 20


class AnalysisResponse(BaseResponse):
    decision: DecisionState = DecisionState.data_gap
    evidence: dict[str, Any] = Field(default_factory=dict)
    risk: dict[str, Any] = Field(default_factory=dict)
    actionability: dict[str, Any] = Field(default_factory=dict)

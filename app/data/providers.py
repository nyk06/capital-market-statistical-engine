from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from app.schemas import EventRecord, OhlcvRow


@dataclass(frozen=True)
class PointInTimeRequirements:
    requires_as_of: bool = True
    requires_source_timestamp: bool = True
    lookahead_bias_controls: list[str] = field(
        default_factory=lambda: [
            "provider records must include as_of or source timestamp",
            "analysis must use data available on or before the requested as_of date",
            "revisions and restatements must be represented explicitly",
        ]
    )


@dataclass(frozen=True)
class CorporateActionPolicy:
    prices_must_be_adjusted: bool = True
    adjustment_fields_required: list[str] = field(
        default_factory=lambda: ["is_corporate_action_adjusted", "adjustment_basis"]
    )
    expectations: list[str] = field(
        default_factory=lambda: [
            "split and dividend adjustments must be documented",
            "raw and adjusted series must not be mixed in one response",
            "provider output must flag unadjusted rows before analysis",
        ]
    )


@dataclass(frozen=True)
class FundamentalRecord:
    ticker: str
    as_of: str
    fiscal_period: str
    metrics: dict[str, float | str | None]
    source: str


@dataclass(frozen=True)
class OwnershipRecord:
    ticker: str
    as_of: str
    holder_type: str
    ownership_percent: float | None
    source: str


@dataclass(frozen=True)
class ProviderCapabilities:
    name: str
    supports_prices: bool = False
    supports_fundamentals: bool = False
    supports_events: bool = False
    supports_ownership: bool = False
    point_in_time: PointInTimeRequirements = field(default_factory=PointInTimeRequirements)
    corporate_actions: CorporateActionPolicy = field(default_factory=CorporateActionPolicy)
    limitations: list[str] = field(default_factory=list)


class MarketDataProvider(Protocol):
    @property
    def capabilities(self) -> ProviderCapabilities:
        """Provider metadata and governance expectations."""

    def get_prices(self, ticker: str, start: str, end: str, *, as_of: str | None = None) -> list[OhlcvRow]:
        """Return OHLCV rows with point-in-time and corporate-action metadata."""

    def get_fundamentals(self, ticker: str, *, as_of: str) -> list[FundamentalRecord]:
        """Return point-in-time fundamental records."""

    def get_events(self, ticker: str, *, start: str, end: str, as_of: str | None = None) -> list[EventRecord]:
        """Return point-in-time event records."""

    def get_ownership(self, ticker: str, *, as_of: str) -> list[OwnershipRecord]:
        """Return point-in-time ownership records."""


def provider_readiness_report(provider: MarketDataProvider) -> dict[str, object]:
    capabilities = provider.capabilities
    gaps: list[str] = []
    if not capabilities.point_in_time.requires_as_of:
        gaps.append("provider does not require point-in-time as_of metadata")
    if not capabilities.corporate_actions.prices_must_be_adjusted:
        gaps.append("provider does not require corporate-action adjusted prices")
    if not capabilities.supports_prices:
        gaps.append("provider does not advertise price support")
    return {
        "provider": capabilities.name,
        "supports_prices": capabilities.supports_prices,
        "supports_fundamentals": capabilities.supports_fundamentals,
        "supports_events": capabilities.supports_events,
        "supports_ownership": capabilities.supports_ownership,
        "point_in_time_controls": capabilities.point_in_time.lookahead_bias_controls,
        "corporate_action_expectations": capabilities.corporate_actions.expectations,
        "data_gaps": gaps,
        "limitations": capabilities.limitations,
        "network_calls": False,
    }

from dataclasses import dataclass

from app.data.providers import (
    FundamentalRecord,
    MarketDataProvider,
    OwnershipRecord,
    ProviderCapabilities,
    provider_readiness_report,
)
from app.schemas import EventRecord, OhlcvRow


@dataclass(frozen=True)
class FakeProvider:
    capabilities: ProviderCapabilities

    def get_prices(self, ticker: str, start: str, end: str, *, as_of: str | None = None) -> list[OhlcvRow]:
        return [
            OhlcvRow(
                date=start,
                open=100,
                high=101,
                low=99,
                close=100,
                volume=1000,
                as_of=as_of,
                is_corporate_action_adjusted=True,
            )
        ]

    def get_fundamentals(self, ticker: str, *, as_of: str) -> list[FundamentalRecord]:
        return [
            FundamentalRecord(
                ticker=ticker,
                as_of=as_of,
                fiscal_period="2025Q4",
                metrics={"revenue": 100.0},
                source="fake",
            )
        ]

    def get_events(self, ticker: str, *, start: str, end: str, as_of: str | None = None) -> list[EventRecord]:
        return [EventRecord(event_date=start, event_type="earnings", source="fake")]

    def get_ownership(self, ticker: str, *, as_of: str) -> list[OwnershipRecord]:
        return [
            OwnershipRecord(
                ticker=ticker,
                as_of=as_of,
                holder_type="institutional",
                ownership_percent=55.0,
                source="fake",
            )
        ]


def test_fake_provider_satisfies_market_data_protocol():
    provider: MarketDataProvider = FakeProvider(
        ProviderCapabilities(
            name="fake",
            supports_prices=True,
            supports_fundamentals=True,
            supports_events=True,
            supports_ownership=True,
            limitations=["test double only"],
        )
    )
    prices = provider.get_prices("AAPL", "2025-01-01", "2025-01-02", as_of="2025-01-03")
    assert prices[0].as_of == "2025-01-03"
    assert prices[0].is_corporate_action_adjusted is True
    assert provider.get_fundamentals("AAPL", as_of="2025-01-03")[0].metrics["revenue"] == 100.0
    assert provider.get_events("AAPL", start="2025-01-01", end="2025-01-02")[0].event_type == "earnings"
    assert provider.get_ownership("AAPL", as_of="2025-01-03")[0].holder_type == "institutional"


def test_provider_readiness_report_exposes_governance_expectations():
    provider = FakeProvider(
        ProviderCapabilities(
            name="fake",
            supports_prices=True,
            supports_fundamentals=False,
            supports_events=False,
            supports_ownership=False,
        )
    )
    report = provider_readiness_report(provider)
    assert report["provider"] == "fake"
    assert report["network_calls"] is False
    assert report["data_gaps"] == []
    assert "analysis must use data available" in " ".join(report["point_in_time_controls"])
    assert "split and dividend adjustments" in " ".join(report["corporate_action_expectations"])


def test_provider_readiness_report_flags_missing_price_controls():
    provider = FakeProvider(ProviderCapabilities(name="incomplete"))
    report = provider_readiness_report(provider)
    assert "provider does not advertise price support" in report["data_gaps"]

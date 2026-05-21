from dataclasses import dataclass, field

import pandas as pd

from app.features.returns import simple_returns


@dataclass(frozen=True)
class EventStudyReport:
    ticker: str
    event_date: str
    pre_event_return: float | None
    event_window_return: float | None
    post_event_return: float | None
    abnormal_post_return: float | None
    warnings: list[str]
    sample_size: int = 0
    missing_values: int = 0
    pre_event_drift: float | None = None
    post_event_drift: float | None = None
    abnormal_event_return: float | None = None
    abnormal_volume: float | None = None
    interpretation: str = "Research-only event study diagnostic."
    limitations: list[str] = field(default_factory=list)


def cumulative_return(returns: pd.Series) -> float | None:
    r = pd.Series(returns).dropna()
    if r.empty:
        return None
    return float((1 + r).prod() - 1)


def _prepare_prices(prices: pd.DataFrame) -> pd.DataFrame:
    df = prices.copy()
    df["date"] = pd.to_datetime(df["date"])
    return df.sort_values("date").reset_index(drop=True)


def _empty_report(ticker: str, event_date: str, warnings: list[str], sample_size: int, missing_values: int) -> EventStudyReport:
    return EventStudyReport(
        ticker=ticker,
        event_date=event_date,
        pre_event_return=None,
        event_window_return=None,
        post_event_return=None,
        abnormal_post_return=None,
        warnings=warnings,
        sample_size=sample_size,
        missing_values=missing_values,
        limitations=["depends on supplied event date and local OHLCV data only"],
    )


def run_event_study(
    ticker: str,
    prices: pd.DataFrame,
    event_date: str,
    benchmark_prices: pd.DataFrame | None = None,
    pre_window: int = 20,
    post_window: int = 20,
) -> EventStudyReport:
    df = _prepare_prices(prices)
    event_ts = pd.to_datetime(event_date)
    sample_size = int(len(df))
    missing_values = int(df.isna().sum().sum())
    warnings: list[str] = []
    if missing_values:
        warnings.append(f"missing values detected: {missing_values}")
    if event_ts not in set(df["date"]):
        warnings.append("event date not present in price data")
        return _empty_report(ticker, event_date, warnings, sample_size, missing_values)
    idx = int(df.index[df["date"] == event_ts][0])
    if idx < pre_window:
        warnings.append("incomplete pre-event window")
    if idx + post_window >= len(df):
        warnings.append("incomplete post-event window")
    ret = simple_returns(df["close"])
    pre = cumulative_return(ret.iloc[max(0, idx - pre_window + 1): idx])
    event_ret = cumulative_return(ret.iloc[idx: idx + 1])
    post = cumulative_return(ret.iloc[idx + 1: min(len(ret), idx + post_window + 1)])
    abnormal_post = None
    abnormal_event = None
    if benchmark_prices is not None:
        b = _prepare_prices(benchmark_prices)
        bret = simple_returns(b["close"])
        if event_ts in set(b["date"]):
            bidx = int(b.index[b["date"] == event_ts][0])
            bevent = cumulative_return(bret.iloc[bidx: bidx + 1])
            bpost = cumulative_return(bret.iloc[bidx + 1: min(len(bret), bidx + post_window + 1)])
            abnormal_event = None if event_ret is None or bevent is None else float(event_ret - bevent)
            abnormal_post = None if post is None or bpost is None else float(post - bpost)
        else:
            warnings.append("event date not present in benchmark data")
    abnormal_volume = None
    if "volume" in df.columns:
        pre_volume = df["volume"].iloc[max(0, idx - pre_window): idx].dropna()
        event_volume = df["volume"].iloc[idx]
        if pre_volume.empty or pre_volume.mean() <= 0 or pd.isna(event_volume):
            warnings.append("insufficient pre-event volume baseline")
        else:
            abnormal_volume = float(event_volume / pre_volume.mean() - 1.0)
    else:
        warnings.append("volume column missing; abnormal volume unavailable")

    return EventStudyReport(
        ticker=ticker,
        event_date=event_date,
        pre_event_return=pre,
        event_window_return=event_ret,
        post_event_return=post,
        abnormal_post_return=abnormal_post,
        warnings=warnings,
        sample_size=sample_size,
        missing_values=missing_values,
        pre_event_drift=pre,
        post_event_drift=post,
        abnormal_event_return=abnormal_event,
        abnormal_volume=abnormal_volume,
        limitations=["depends on supplied event date and local OHLCV data only"],
    )

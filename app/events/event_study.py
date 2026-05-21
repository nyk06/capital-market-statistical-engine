from dataclasses import dataclass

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


def cumulative_return(returns: pd.Series) -> float | None:
    r = pd.Series(returns).dropna()
    if r.empty:
        return None
    return float((1 + r).prod() - 1)


def run_event_study(
    ticker: str,
    prices: pd.DataFrame,
    event_date: str,
    benchmark_prices: pd.DataFrame | None = None,
    pre_window: int = 20,
    post_window: int = 20,
) -> EventStudyReport:
    df = prices.copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)
    event_ts = pd.to_datetime(event_date)
    if event_ts not in set(df["date"]):
        return EventStudyReport(ticker, event_date, None, None, None, None, ["event date not present in price data"])
    idx = int(df.index[df["date"] == event_ts][0])
    warnings: list[str] = []
    if idx < pre_window:
        warnings.append("incomplete pre-event window")
    if idx + post_window >= len(df):
        warnings.append("incomplete post-event window")
    ret = simple_returns(df["close"])
    pre = cumulative_return(ret.iloc[max(0, idx - pre_window + 1): idx + 1])
    event_ret = cumulative_return(ret.iloc[max(0, idx): min(len(ret), idx + 2)])
    post = cumulative_return(ret.iloc[idx + 1: min(len(ret), idx + post_window + 1)])
    abnormal = None
    if benchmark_prices is not None and post is not None:
        b = benchmark_prices.copy()
        b["date"] = pd.to_datetime(b["date"])
        b = b.sort_values("date").reset_index(drop=True)
        bret = simple_returns(b["close"])
        if event_ts in set(b["date"]):
            bidx = int(b.index[b["date"] == event_ts][0])
            bpost = cumulative_return(bret.iloc[bidx + 1: min(len(bret), bidx + post_window + 1)])
            abnormal = None if bpost is None else float(post - bpost)
        else:
            warnings.append("event date not present in benchmark data")
    return EventStudyReport(ticker, event_date, pre, event_ret, post, abnormal, warnings)

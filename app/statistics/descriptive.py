from dataclasses import dataclass

import pandas as pd
from scipy import stats

from app.schemas import OutcomeType, VariableScale


@dataclass(frozen=True)
class NumericSummary:
    n: int
    missing: int
    mean: float | None
    median: float | None
    std: float | None
    variance: float | None
    minimum: float | None
    maximum: float | None
    range: float | None
    iqr: float | None
    mad: float | None
    skewness: float | None
    kurtosis: float | None
    percentiles: dict[str, float]
    warnings: list[str]


def classify_variable_scale(series: pd.Series) -> VariableScale:
    s = pd.Series(series).dropna()
    if s.empty:
        return VariableScale.unknown
    if pd.api.types.is_bool_dtype(s):
        return VariableScale.nominal
    if pd.api.types.is_numeric_dtype(s):
        # Ratio is the safest default for financial quantities with a meaningful zero.
        return VariableScale.ratio
    return VariableScale.nominal


def classify_variable_kind(series: pd.Series, time_to_event: bool = False) -> OutcomeType:
    if time_to_event:
        return OutcomeType.time_to_event
    s = pd.Series(series).dropna()
    if s.empty:
        return OutcomeType.categorical
    if pd.api.types.is_bool_dtype(s):
        return OutcomeType.binary
    unique_count = int(s.nunique())
    if pd.api.types.is_numeric_dtype(s):
        if unique_count <= 2:
            return OutcomeType.binary
        return OutcomeType.continuous
    return OutcomeType.categorical


def median_absolute_deviation(series: pd.Series) -> float | None:
    clean = pd.Series(series).dropna().astype(float)
    if clean.empty:
        return None
    med = float(clean.median())
    return float((clean - med).abs().median())


def summarize_numeric(series: pd.Series) -> NumericSummary:
    s = pd.Series(series)
    missing = int(s.isna().sum())
    clean = s.dropna().astype(float)
    warnings: list[str] = []
    if clean.empty:
        return NumericSummary(0, missing, None, None, None, None, None, None, None, None, None, None, None, {}, ["no valid numeric observations"])
    q = clean.quantile([0.05, 0.25, 0.5, 0.75, 0.95])
    iqr = float(q.loc[0.75] - q.loc[0.25])
    mad = median_absolute_deviation(clean)
    skewness = float(stats.skew(clean, bias=False)) if len(clean) >= 3 else None
    kurtosis = float(stats.kurtosis(clean, fisher=True, bias=False)) if len(clean) >= 4 else None
    if skewness is not None and abs(skewness) > 1:
        warnings.append("high skewness; prefer median/IQR and robust tests")
    if kurtosis is not None and kurtosis > 3:
        warnings.append("heavy tails; use robust statistics and tail-risk metrics")
    return NumericSummary(
        n=int(len(clean)),
        missing=missing,
        mean=float(clean.mean()),
        median=float(clean.median()),
        std=float(clean.std(ddof=1)) if len(clean) > 1 else 0.0,
        variance=float(clean.var(ddof=1)) if len(clean) > 1 else 0.0,
        minimum=float(clean.min()),
        maximum=float(clean.max()),
        range=float(clean.max() - clean.min()),
        iqr=iqr,
        mad=mad,
        skewness=skewness,
        kurtosis=kurtosis,
        percentiles={str(int(k * 100)): float(v) for k, v in q.items()},
        warnings=warnings,
    )


def summarize_categorical(series: pd.Series) -> pd.DataFrame:
    s = pd.Series(series).fillna("<MISSING>")
    counts = s.value_counts(dropna=False)
    total = counts.sum()
    return pd.DataFrame({
        "frequency": counts,
        "relative_frequency": counts / total,
        "cumulative_frequency": counts.cumsum(),
        "cumulative_percent": counts.cumsum() / total,
    })


def recommended_graph(variable_kind: str) -> str:
    mapping = {
        "continuous": "histogram_with_density",
        "binary": "bar_chart",
        "categorical": "bar_chart",
        "ordinal": "ordered_bar_chart",
        "time_to_event": "survival_curve",
    }
    return mapping.get(variable_kind, "inspect_data_first")

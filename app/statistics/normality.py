from dataclasses import dataclass

import pandas as pd
from scipy import stats


@dataclass(frozen=True)
class NormalityReport:
    n: int
    method: str
    statistic: float | None
    p_value: float | None
    normality_rejected: bool | None
    warnings: list[str]


def normality_diagnostics(series: pd.Series, alpha: float = 0.05) -> NormalityReport:
    clean = pd.Series(series).dropna().astype(float)
    n = len(clean)
    warnings: list[str] = []
    if n < 3:
        return NormalityReport(
            n,
            "insufficient_data",
            None,
            None,
            None,
            ["too few observations for normality testing"],
        )
    if n < 30:
        warnings.append("small sample; normality tests have low power")
    skewness = float(stats.skew(clean, bias=False)) if n >= 3 else None
    kurtosis = float(stats.kurtosis(clean, fisher=True, bias=False)) if n >= 4 else None
    if skewness is not None and abs(skewness) > 1:
        warnings.append("high skewness; prefer robust/nonparametric method")
    if kurtosis is not None and kurtosis > 3:
        warnings.append("fat-tailed distribution; prefer robust/nonparametric method")
    if n <= 5000:
        stat, p = stats.shapiro(clean)
        method = "shapiro"
    else:
        stat, p = stats.normaltest(clean)
        method = "dagostino_pearson"
    rejected = bool(p < alpha)
    if rejected:
        warnings.append("normality rejected; prefer robust/nonparametric method")
    return NormalityReport(n, method, float(stat), float(p), rejected, warnings)

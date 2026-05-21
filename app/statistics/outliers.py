from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class OutlierReport:
    n: int
    iqr_lower: float | None
    iqr_upper: float | None
    iqr_outlier_count: int
    iqr_outlier_rate: float
    mad_outlier_count: int
    mad_outlier_rate: float
    warnings: list[str]


def outlier_diagnostics(
    series: pd.Series,
    iqr_multiplier: float = 1.5,
    mad_z_threshold: float = 3.5,
) -> OutlierReport:
    clean = pd.Series(series).dropna().astype(float)
    n = len(clean)
    if n == 0:
        return OutlierReport(0, None, None, 0, 0.0, 0, 0.0, ["no valid numeric observations"])

    q1 = float(clean.quantile(0.25))
    q3 = float(clean.quantile(0.75))
    iqr = q3 - q1
    iqr_lower = q1 - iqr_multiplier * iqr
    iqr_upper = q3 + iqr_multiplier * iqr
    iqr_mask = (clean < iqr_lower) | (clean > iqr_upper)
    iqr_outlier_count = int(iqr_mask.sum())
    iqr_outlier_rate = float(iqr_outlier_count / n)

    median = float(clean.median())
    mad = float((clean - median).abs().median())
    if mad == 0:
        mad_mask = clean != median
        mad_outlier_count = int(mad_mask.sum())
        mad_outlier_rate = float(mad_outlier_count / n)
    else:
        robust_z = 0.6745 * (clean - median) / mad
        mad_mask = robust_z.abs() > mad_z_threshold
        mad_outlier_count = int(mad_mask.sum())
        mad_outlier_rate = float(mad_outlier_count / n)

    warnings: list[str] = []
    outlier_rate = max(iqr_outlier_rate, mad_outlier_rate)
    if outlier_rate >= 0.05:
        warnings.append("non-trivial outlier burden; prefer robust/nonparametric method")
    elif outlier_rate > 0:
        warnings.append("some outliers detected; check robustness")

    return OutlierReport(
        n=n,
        iqr_lower=iqr_lower,
        iqr_upper=iqr_upper,
        iqr_outlier_count=iqr_outlier_count,
        iqr_outlier_rate=iqr_outlier_rate,
        mad_outlier_count=mad_outlier_count,
        mad_outlier_rate=mad_outlier_rate,
        warnings=warnings,
    )

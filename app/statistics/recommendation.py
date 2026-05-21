from dataclasses import dataclass

from app.statistics.normality import NormalityReport
from app.statistics.outliers import OutlierReport


@dataclass(frozen=True)
class MethodFamilyRecommendation:
    label: str
    reasons: list[str]


def recommend_method_family(
    normality_report: NormalityReport,
    outlier_report: OutlierReport,
) -> MethodFamilyRecommendation:
    reasons: list[str] = []
    if normality_report.normality_rejected:
        reasons.append("normality rejected")
    for warning in normality_report.warnings:
        if "skewness" in warning or "fat-tailed" in warning:
            reasons.append(warning)
    if outlier_report.iqr_outlier_rate >= 0.05 or outlier_report.mad_outlier_rate >= 0.05:
        reasons.append("non-trivial outlier burden")

    if reasons:
        return MethodFamilyRecommendation("prefer_robust_nonparametric", reasons)
    return MethodFamilyRecommendation("parametric_ok", ["assumptions broadly acceptable"])

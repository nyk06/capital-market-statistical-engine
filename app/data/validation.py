from collections.abc import Iterable
from dataclasses import dataclass

import pandas as pd

from app.schemas import DataQualityGrade, OhlcvRow

REQUIRED_OHLCV_COLUMNS = ["date", "open", "high", "low", "close", "volume"]


@dataclass(frozen=True)
class DataQualityReport:
    grade: DataQualityGrade
    score: float
    issues: list[str]
    observations: int
    missing_values: int
    corporate_action_adjustment_flag: str | None


def ohlcv_rows_to_frame(rows: Iterable[OhlcvRow]) -> pd.DataFrame:
    df = pd.DataFrame([r.model_dump() for r in rows])
    return normalize_ohlcv_frame(df)


def normalize_ohlcv_frame(df: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in REQUIRED_OHLCV_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"missing required OHLCV columns: {missing}")
    out = df.copy()
    out["date"] = pd.to_datetime(out["date"], errors="coerce")
    out.attrs["input_non_monotonic_timestamps"] = not out["date"].is_monotonic_increasing
    out = out.sort_values("date").reset_index(drop=True)
    return out


def validate_ohlcv_frame(df: pd.DataFrame) -> DataQualityReport:
    issues: list[str] = []
    corporate_action_flag: str | None = None
    if df.empty:
        return DataQualityReport(DataQualityGrade.fail, 0.0, ["empty dataset"], 0, 0, None)
    missing_values = int(df[REQUIRED_OHLCV_COLUMNS].isna().sum().sum())
    if missing_values:
        issues.append(f"missing values: {missing_values}")
    if df["date"].isna().any():
        issues.append("invalid dates detected")
    if df["date"].duplicated().any():
        issues.append("duplicate dates detected")
    if bool(df.attrs.get("input_non_monotonic_timestamps", False)):
        issues.append("non-monotonic timestamps detected in input order")
    price_cols = ["open", "high", "low", "close"]
    if (df[price_cols] <= 0).any().any():
        issues.append("non-positive prices detected")
    if (df["volume"] <= 0).any():
        issues.append("non-positive volume detected")
    if (df["high"] < df[["open", "low", "close"]].max(axis=1)).any():
        issues.append("high price inconsistent with OHLC")
    if (df["low"] > df[["open", "high", "close"]].min(axis=1)).any():
        issues.append("low price inconsistent with OHLC")
    if "is_corporate_action_adjusted" not in df.columns:
        issues.append("corporate-action adjustment flag missing")
        corporate_action_flag = "missing"
    else:
        adjusted = df["is_corporate_action_adjusted"]
        if adjusted.isna().any():
            issues.append("corporate-action adjustment flag contains missing values")
            corporate_action_flag = "missing_values"
        else:
            bool_values = adjusted.astype(bool)
            if adjusted.nunique() > 1:
                issues.append("mixed corporate-action adjustment flags detected")
                corporate_action_flag = "mixed"
            elif not bool_values.all():
                issues.append("unadjusted corporate-action rows detected")
                corporate_action_flag = "unadjusted_present"
            else:
                corporate_action_flag = "all_adjusted"

    score = max(0.0, 100.0 - 15.0 * len(issues) - min(30.0, missing_values * 2.0))
    if score >= 90:
        grade = DataQualityGrade.a
    elif score >= 75:
        grade = DataQualityGrade.b
    elif score >= 60:
        grade = DataQualityGrade.c
    elif score >= 40:
        grade = DataQualityGrade.d
    else:
        grade = DataQualityGrade.fail
    return DataQualityReport(
        grade,
        score,
        issues,
        int(len(df)),
        missing_values,
        corporate_action_flag,
    )

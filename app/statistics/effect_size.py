import math

import pandas as pd


def cohen_d(x: pd.Series, y: pd.Series | None = None, mu: float = 0.0) -> float:
    x_clean = pd.Series(x).dropna().astype(float)
    if y is None:
        sd = x_clean.std(ddof=1)
        if sd == 0:
            return math.inf if x_clean.mean() != mu else 0.0
        return float((x_clean.mean() - mu) / sd)
    y_clean = pd.Series(y).dropna().astype(float)
    nx, ny = len(x_clean), len(y_clean)
    if nx < 2 or ny < 2:
        raise ValueError("cohen_d requires at least 2 observations per group")
    pooled = math.sqrt(((nx - 1) * x_clean.var(ddof=1) + (ny - 1) * y_clean.var(ddof=1)) / (nx + ny - 2))
    if pooled == 0:
        return 0.0
    return float((x_clean.mean() - y_clean.mean()) / pooled)


def cliffs_delta(x: pd.Series, y: pd.Series) -> float:
    a = pd.Series(x).dropna().astype(float).to_numpy()
    b = pd.Series(y).dropna().astype(float).to_numpy()
    if len(a) == 0 or len(b) == 0:
        raise ValueError("cliffs_delta requires non-empty samples")
    greater = sum(1 for i in a for j in b if i > j)
    less = sum(1 for i in a for j in b if i < j)
    return float((greater - less) / (len(a) * len(b)))


def odds_ratio(a: int, b: int, c: int, d: int, correction: float = 0.5) -> float:
    # 2x2 table: [[a,b],[c,d]]; Haldane-Anscombe correction protects zeros.
    aa, bb, cc, dd = [v + correction for v in (a, b, c, d)]
    return float((aa * dd) / (bb * cc))

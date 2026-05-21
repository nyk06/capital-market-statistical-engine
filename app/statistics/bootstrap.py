import numpy as np
import pandas as pd


def bootstrap_ci(series: pd.Series, statistic="mean", confidence: float = 0.95, n_boot: int = 1000, seed: int = 42) -> tuple[float, float]:
    if confidence <= 0 or confidence >= 1:
        raise ValueError("confidence must be between 0 and 1")
    if n_boot < 100:
        raise ValueError("n_boot must be at least 100")
    clean = pd.Series(series).dropna().astype(float).to_numpy()
    if clean.size == 0:
        raise ValueError("bootstrap requires at least one observation")
    rng = np.random.default_rng(seed)
    stats = []
    for _ in range(n_boot):
        sample = rng.choice(clean, size=clean.size, replace=True)
        if statistic == "mean":
            stats.append(float(np.mean(sample)))
        elif statistic == "median":
            stats.append(float(np.median(sample)))
        else:
            raise ValueError(f"unsupported statistic: {statistic}")
    alpha = 1.0 - confidence
    return (float(np.quantile(stats, alpha / 2)), float(np.quantile(stats, 1 - alpha / 2)))

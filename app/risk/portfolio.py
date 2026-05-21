from collections import defaultdict

from app.schemas import Position


def position_weights(positions: list[Position]) -> dict[str, float]:
    known = [p for p in positions if p.market_value is not None]
    total = sum(float(p.market_value) for p in known)
    if total <= 0:
        return {}
    return {p.ticker.upper(): float(p.market_value) / total for p in known}


def herfindahl_index(weights: dict[str, float]) -> float:
    return float(sum(w * w for w in weights.values()))


def sector_weights(positions: list[Position]) -> dict[str, float]:
    known = [p for p in positions if p.market_value is not None]
    total = sum(float(p.market_value) for p in known)
    if total <= 0:
        return {}
    out: dict[str, float] = defaultdict(float)
    for p in known:
        out[p.sector or "UNKNOWN"] += float(p.market_value) / total
    return dict(out)

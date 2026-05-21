import pandas as pd

from app.features.returns import simple_returns


def classify_simple_regime(prices: pd.Series, vol_window: int = 20) -> dict[str, str | float]:
    returns = simple_returns(prices).dropna()
    if len(returns) < vol_window:
        return {"regime": "DATA_GAP", "reason": "insufficient observations"}
    recent_return = float(pd.Series(prices).iloc[-1] / pd.Series(prices).iloc[-vol_window] - 1.0)
    vol = float(returns.rolling(vol_window).std().iloc[-1])
    if recent_return > 0.05 and vol < returns.std():
        regime = "risk_on_momentum"
    elif recent_return < -0.05 and vol > returns.std():
        regime = "risk_off_high_volatility"
    elif vol > returns.std() * 1.25:
        regime = "high_volatility_chop"
    else:
        regime = "neutral"
    return {"regime": regime, "recent_return": recent_return, "rolling_volatility": vol}

import pytest

from app.risk.portfolio import herfindahl_index, position_weights, sector_weights
from app.risk.sizing import liquidity_capped_size, risk_budget_position_size
from app.schemas import Position


def test_position_weights_and_hhi():
    positions = [Position(ticker="A", quantity=1, market_value=100, sector="Tech"), Position(ticker="B", quantity=1, market_value=100, sector="Health")]
    weights = position_weights(positions)
    assert weights["A"] == 0.5
    assert herfindahl_index(weights) == 0.5
    assert sector_weights(positions)["Tech"] == 0.5


def test_position_sizing():
    assert risk_budget_position_size(10000, 0.01, 10, 9) == 100
    assert liquidity_capped_size(1000, 10000, 0.05) == 500


def test_position_sizing_rejects_invalid_inputs():
    with pytest.raises(ValueError):
        risk_budget_position_size(0, 0.01, 10, 9)
    with pytest.raises(ValueError):
        liquidity_capped_size(-1, 10000)
    with pytest.raises(ValueError):
        liquidity_capped_size(100, 10000, 0)

from app.core.observability import decision_trace, fingerprint_inputs, model_card


def test_fingerprint_inputs_is_stable_and_short():
    first = fingerprint_inputs({"ticker": "AAPL", "rows": 10})
    second = fingerprint_inputs({"rows": 10, "ticker": "AAPL"})
    assert first == second
    assert len(first) == 16


def test_decision_trace_links_methods_assumptions_and_limitations():
    trace = decision_trace(
        endpoint="/v1/analyze_ohlcv",
        input_summary={"ticker": "AAPL", "rows": 40},
        methods=["OHLCV validation"],
        assumptions=["caller supplied data"],
        limitations=["research only"],
    )
    assert trace["endpoint"] == "/v1/analyze_ohlcv"
    assert trace["input_fingerprint"]
    assert trace["methods"] == ["OHLCV validation"]
    assert trace["assumptions"] == ["caller supplied data"]
    assert trace["limitations"] == ["research only"]
    assert trace["calculation_version"]


def test_model_card_is_research_only_and_excludes_execution():
    card = model_card(
        name="Decision Scoring Engine",
        purpose="Conditional research-state scoring.",
        methods=["weighted scoring"],
        assumptions=["validated inputs"],
        limitations=["research only"],
    )
    assert card["research_only"] is True
    assert "real-money order routing" in card["not_for"]

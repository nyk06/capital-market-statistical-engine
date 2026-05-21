from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def sample_rows(n=40):
    return [
        {
            "date": f"2025-01-{(i % 28) + 1:02d}",
            "open": 100 + i,
            "high": 101 + i,
            "low": 99 + i,
            "close": 100 + i,
            "volume": 1000 + i,
        }
        for i in range(n)
    ]


def test_health_and_ready():
    assert client.get("/health").status_code == 200
    health = client.get("/v1/health").json()
    ready = client.get("/v1/ready").json()
    assert health["status"] == "ok"
    assert health["research_only"] is True
    assert health["live_trading"] is False
    assert ready["research_only"] is True
    assert ready["status"] == "ready"


def test_method_endpoint():
    res = client.post(
        "/v1/select_statistical_method",
        json={
            "research_question": "x",
            "outcome_type": "continuous",
            "groups": 2,
            "normality_assumed": True,
        },
    )
    assert res.status_code == 200
    assert "Welch" in res.json()["recommended_primary_method"]


def test_describe_dataset_endpoint():
    res = client.post(
        "/v1/describe_dataset",
        json={
            "rows": [
                {"close": 100.0, "sector": "tech"},
                {"close": 101.5, "sector": "tech"},
                {"close": 102.0, "sector": "finance"},
                {"close": None, "sector": "finance"},
            ]
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert body["observations"] == 4
    assert body["variables"]["close"]["kind"] == "continuous"
    assert body["variables"]["close"]["numeric_summary"]["missing"] == 1
    assert "close: 1 missing values" in body["data_gaps"]


def test_score_signal_endpoint():
    res = client.post("/v1/score_signal", json={"evidence": 90, "robustness": 90, "risk": 20, "actionability": 90})
    assert res.status_code == 200
    assert res.json()["decision"] == "BUY_SETUP"
    assert res.json()["research_only"] is True


def test_analyze_portfolio_schema():
    res = client.post("/v1/analyze_portfolio", json={"positions": [{"ticker": "AAPL", "quantity": 1}]})
    assert res.status_code == 200
    assert res.json()["decision"] == "DATA_GAP"


def test_analyze_ohlcv():
    rows = sample_rows(40)
    res = client.post("/v1/analyze_ohlcv", json={"ticker": "TEST", "rows": rows})
    assert res.status_code == 200
    body = res.json()
    assert "return_summary" in body["evidence"]
    assert body["research_only"] is True


def test_event_study_endpoint():
    rows = sample_rows(40)
    res = client.post("/v1/event_study", json={"ticker": "TEST", "event_date": "2025-01-10", "rows": rows})
    assert res.status_code == 200
    assert "event_study" in res.json()["evidence"]


def test_openapi_exposes_gpt_actions_paths():
    schema = client.get("/openapi.json").json()
    paths = schema["paths"]
    for path in [
        "/v1/health",
        "/v1/select_statistical_method",
        "/v1/describe_dataset",
        "/v1/analyze_ohlcv",
        "/v1/event_study",
        "/v1/analyze_portfolio",
        "/v1/score_signal",
    ]:
        assert path in paths

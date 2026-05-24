from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def assert_governed_response(body, endpoint):
    assert body["analysis_id"].startswith("analysis_")
    assert body["calculation_version"]
    assert body["audit_trace"]["endpoint"] == endpoint
    assert body["audit_trace"]["input_fingerprint"]
    assert body["audit_trace"]["methods"]
    assert body["audit_trace"]["assumptions"]
    assert body["audit_trace"]["limitations"]
    assert body["model_card"]["research_only"] is True
    assert "broker execution" in body["model_card"]["not_for"]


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


def test_static_app_shell_loads():
    app_response = client.get("/app")
    js_response = client.get("/static/app.js")
    css_response = client.get("/static/styles.css")
    assert app_response.status_code == 200
    assert js_response.status_code == 200
    assert css_response.status_code == 200
    assert "מנוע מחקר שוק ההון" in app_response.text
    assert "/v1/analyze_ohlcv" in js_response.text
    assert ".workspace" in css_response.text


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
    body = res.json()
    assert "Welch" in body["recommended_primary_method"]
    assert_governed_response(body, "/v1/select_statistical_method")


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
    assert_governed_response(body, "/v1/describe_dataset")


def test_score_signal_endpoint():
    res = client.post("/v1/score_signal", json={"evidence": 90, "robustness": 90, "risk": 20, "actionability": 90})
    assert res.status_code == 200
    body = res.json()
    assert body["decision"] == "BUY_SETUP"
    assert body["research_only"] is True
    assert_governed_response(body, "/v1/score_signal")


def test_analyze_portfolio_schema():
    res = client.post("/v1/analyze_portfolio", json={"positions": [{"ticker": "AAPL", "quantity": 1}]})
    assert res.status_code == 200
    body = res.json()
    assert body["decision"] == "DATA_GAP"
    assert_governed_response(body, "/v1/analyze_portfolio")


def test_analyze_ohlcv():
    rows = sample_rows(40)
    res = client.post("/v1/analyze_ohlcv", json={"ticker": "TEST", "rows": rows})
    assert res.status_code == 200
    body = res.json()
    assert "return_summary" in body["evidence"]
    assert body["research_only"] is True
    assert_governed_response(body, "/v1/analyze_ohlcv")


def test_event_study_endpoint():
    rows = sample_rows(40)
    res = client.post("/v1/event_study", json={"ticker": "TEST", "event_date": "2025-01-10", "rows": rows})
    assert res.status_code == 200
    body = res.json()
    assert "event_study" in body["evidence"]
    assert_governed_response(body, "/v1/event_study")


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


def test_openapi_exposes_api_key_security_scheme():
    schema = client.get("/openapi.json").json()
    assert schema["components"]["securitySchemes"]["APIKeyHeader"]["in"] == "header"
    assert schema["components"]["securitySchemes"]["APIKeyHeader"]["name"] == "X-API-Key"
    assert "security" not in schema["paths"]["/v1/health"]["get"]
    assert schema["paths"]["/v1/analyze_ohlcv"]["post"]["security"] == [{"APIKeyHeader": []}]

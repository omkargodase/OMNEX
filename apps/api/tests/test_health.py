from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_reports_mock_market_data():
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["market_data"] == "MOCK"


def test_mock_instruments():
    response = client.get("/api/v1/instruments")
    assert response.status_code == 200
    symbols = {item["symbol"] for item in response.json()}
    assert {"NIFTY", "BANKNIFTY", "SENSEX"} <= symbols


def test_mock_bars_are_marked_mock():
    response = client.get("/api/v1/instruments/NIFTY/bars")
    assert response.status_code == 200
    bars = response.json()
    assert bars
    assert bars[0]["metadata"]["data_origin"] == "MOCK"


def test_mock_options_chain_contains_execution_fields():
    response = client.get("/api/v1/options-chain/NIFTY")
    assert response.status_code == 200
    snapshot = response.json()
    assert snapshot["metadata"]["data_origin"] == "MOCK"
    assert snapshot["rows"]
    row = snapshot["rows"][0]
    assert "bid" in row
    assert "ask" in row
    assert "bid_quantity" in row
    assert "ask_quantity" in row

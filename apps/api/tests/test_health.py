from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.config import Settings
import app.main as main_module
from app.main import app

client = TestClient(app)


def test_health_reports_mock_market_data_and_connected_services(monkeypatch):
    async def healthy_database():
        return "CONNECTED"

    monkeypatch.setattr(main_module, "database_connection_status", healthy_database, raising=False)
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["backend"] == "CONNECTED"
    assert body["database"] == "CONNECTED"
    assert body["market_data"] == "MOCK"
    assert body["market_data_provider"] == "NOT_CONFIGURED"


def test_health_reports_database_disconnected_without_false_backend_failure(monkeypatch):
    async def unavailable_database():
        return "DISCONNECTED"

    monkeypatch.setattr(main_module, "database_connection_status", unavailable_database, raising=False)
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["backend"] == "CONNECTED"
    assert response.json()["database"] == "DISCONNECTED"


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
    assert bars[0]["metadata"]["data_quality"] == "SIMULATED"


def test_mock_bars_are_completed_five_minute_intervals():
    response = client.get("/api/v1/instruments/NIFTY/bars")
    bars = response.json()
    now = datetime.now(timezone.utc)

    for bar in bars:
        start = datetime.fromisoformat(bar["bar_start"])
        end = datetime.fromisoformat(bar["bar_end"])
        assert start.tzinfo is not None and end.tzinfo is not None
        assert end > start
        assert end - start == timedelta(minutes=5)
        assert end.minute % 5 == 0
        assert end.second == 0 and end.microsecond == 0
        assert end <= now
        assert bar["high"] >= max(bar["open"], bar["close"])
        assert bar["low"] <= min(bar["open"], bar["close"])
        assert bar["volume"] >= 0

    latest_end = datetime.fromisoformat(bars[-1]["bar_end"])
    assert now - latest_end < timedelta(minutes=5)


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
    for option in snapshot["rows"]:
        contract = option["contract"]
        assert contract["expiry"] > snapshot["snapshot_timestamp"][:10]
        assert contract["expiry"] in contract["symbol"]


def test_unknown_mock_instrument_is_rejected():
    bars = client.get("/api/v1/instruments/UNKNOWN/bars")
    chain = client.get("/api/v1/options-chain/UNKNOWN")

    assert bars.status_code == 404
    assert chain.status_code == 404


def test_live_market_data_cannot_be_enabled_in_milestone_one():
    try:
        Settings(mock_market_data=False)
    except ValidationError:
        return
    raise AssertionError("non-mock market data configuration should be rejected")

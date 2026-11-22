import os

import pytest


pytestmark = pytest.mark.skipif(
    os.getenv("OMNEX_RUN_PG_TESTS") != "1",
    reason="requires an explicitly configured PostgreSQL integration database",
)


def test_mock_five_minute_candles_can_be_stored_and_retrieved(postgres_client):
    stored = postgres_client.post("/api/v1/mock-data/instruments/NIFTY/bars")
    assert stored.status_code == 200
    assert stored.json()
    assert all(bar["metadata"]["data_origin"] == "MOCK" for bar in stored.json())

    retrieved = postgres_client.get("/api/v1/stored-market-data/instruments/NIFTY/bars")
    assert retrieved.status_code == 200
    assert retrieved.json()
    assert retrieved.json()[-1]["bar_end"] == stored.json()[-1]["bar_end"]


def test_mock_options_chain_can_be_stored_and_queried(postgres_client):
    stored = postgres_client.post("/api/v1/mock-data/options-chain/NIFTY")
    assert stored.status_code == 201
    assert stored.json()["snapshot_id"]
    assert stored.json()["data_origin"] == "MOCK"

    retrieved = postgres_client.get("/api/v1/stored-market-data/options-chain/NIFTY")
    assert retrieved.status_code == 200
    snapshot = retrieved.json()
    assert snapshot["underlying"] == "NIFTY"
    assert snapshot["metadata"]["data_origin"] == "MOCK"
    assert snapshot["rows"]

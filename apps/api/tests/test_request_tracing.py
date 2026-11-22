import json
import logging
import re

from fastapi.testclient import TestClient
import pytest

import app.main as main_module
from app.main import app

client = TestClient(app)
request_logger = logging.getLogger("omnex.request")


@pytest.fixture(autouse=True)
def mock_database_health(monkeypatch):
    async def connected():
        return "CONNECTED"

    monkeypatch.setattr(main_module, "database_connection_status", connected)


def test_request_trace_id_is_generated_returned_and_logged(caplog):
    request_logger.addHandler(caplog.handler)
    with caplog.at_level(logging.INFO, logger="omnex.request"):
        try:
            response = client.get("/health")
        finally:
            request_logger.removeHandler(caplog.handler)

    trace_id = response.headers["X-Trace-ID"]
    assert re.fullmatch(r"[0-9a-f-]{36}", trace_id)
    record = next(record for record in caplog.records if record.name == "omnex.request")
    fields = json.loads(record.getMessage())
    assert fields["event"] == "http_request_completed"
    assert fields["trace_id"] == trace_id
    assert fields["http_method"] == "GET"
    assert fields["http_path"] == "/health"
    assert fields["http_status_code"] == 200
    assert fields["duration_ms"] >= 0


def test_valid_request_trace_id_is_propagated():
    response = client.get("/health", headers={"X-Trace-ID": "test.trace-42"})

    assert response.headers["X-Trace-ID"] == "test.trace-42"


def test_invalid_request_trace_id_is_replaced():
    response = client.get("/health", headers={"X-Trace-ID": "bad value"})

    assert response.status_code == 200
    assert response.headers["X-Trace-ID"] != "bad value"
    assert re.fullmatch(r"[0-9a-f-]{36}", response.headers["X-Trace-ID"])


def test_not_found_response_also_has_trace_id():
    response = client.get("/not-a-route")

    assert response.status_code == 404
    assert response.headers["X-Trace-ID"]

"""Tests for the health check."""

import os

import pytest
from fastapi.testclient import TestClient

from ruleproof import database
from ruleproof.main import app, get_settings
from ruleproof.settings import Settings

# Port 1 has nothing listening, so connecting is refused at once.
NO_DATABASE = "postgresql://user:not-a-real-password@127.0.0.1:1/none"


@pytest.fixture
def client():
    app.dependency_overrides[get_settings] = lambda: Settings(database_url=NO_DATABASE)
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_healthy_when_the_database_answers(client, monkeypatch):
    monkeypatch.setattr(database, "is_reachable", lambda url: True)
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"api": True, "database": True}


def test_unhealthy_when_the_database_is_down(client):
    response = client.get("/api/health")
    assert response.status_code == 503
    assert response.json() == {"api": True, "database": False}


def test_failed_check_does_not_log_the_password(client, caplog):
    client.get("/api/health")
    assert "Database check failed" in caplog.text
    assert "not-a-real-password" not in caplog.text


def test_missing_database_address_stops_startup(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with pytest.raises(ValueError, match="database_url"):
        Settings()


@pytest.mark.skipif("TEST_DATABASE_URL" not in os.environ, reason="needs a real PostgreSQL")
def test_real_database_answers():
    assert database.is_reachable(os.environ["TEST_DATABASE_URL"])

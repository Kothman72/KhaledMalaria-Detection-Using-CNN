import shutil
import sqlite3
import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app import SOURCE, SOURCE_URL, create_app, parse_origins


@pytest.fixture
def database():
    directory = Path("backend") / f".test-data-{uuid.uuid4().hex}"
    directory.mkdir()
    try:
        yield str(directory / "statistics.sqlite3")
    finally:
        shutil.rmtree(directory)


def test_published_statistics_and_read_only_api(database):
    with TestClient(create_app(database, "")) as client:
        response = client.get("/api/statistics")
        assert response.status_code == 200
        assert response.json() == {
            "year": 2023,
            "source": SOURCE,
            "source_url": SOURCE_URL,
            "global": {"cases_millions": 263.0, "deaths": 597000},
            "regions": [{"name": "WHO African Region", "cases_percent": 94.0}],
        }
        assert client.post("/api/statistics", json={}).status_code == 405
        assert "access-control-allow-origin" not in client.get(
            "/api/statistics", headers={"Origin": "https://example.com"}
        ).headers


def test_persisted_data_is_not_overwritten_on_restart(database):
    with TestClient(create_app(database, "")):
        with sqlite3.connect(database) as connection:
            connection.execute("UPDATE statistics SET deaths = 597001 WHERE year = 2023")
    with TestClient(create_app(database, "")) as client:
        assert client.get("/api/statistics").json()["global"]["deaths"] == 597001


def test_latest_published_year_and_optional_population(database):
    with TestClient(create_app(database, "")) as client:
        with sqlite3.connect(database) as connection:
            connection.execute(
                "INSERT INTO statistics VALUES (?, ?, ?, ?, ?, ?)",
                (2024, "Example source", SOURCE_URL, 200.0, 100, 2.5),
            )
        response = client.get("/api/statistics")
        assert response.status_code == 200
        assert response.json()["year"] == 2024
        assert response.json()["global"]["population_at_risk_billions"] == 2.5
        assert response.json()["regions"] == []


@pytest.mark.parametrize(
    "statement",
    [
        "UPDATE regions SET cases_percent = 101",
        "UPDATE statistics SET source_url = 'not-a-url'",
        "UPDATE statistics SET deaths = 'invalid'",
    ],
)
def test_corrupt_data_returns_safe_error(database, statement):
    with TestClient(create_app(database, "")) as client:
        with sqlite3.connect(database) as connection:
            connection.execute("PRAGMA ignore_check_constraints = ON")
            connection.execute(statement)
        response = client.get("/api/statistics")
        assert response.status_code == 503
        assert response.json() == {"detail": "Statistics are unavailable"}


def test_empty_database_returns_safe_error(database):
    with TestClient(create_app(database, "")) as client:
        with sqlite3.connect(database) as connection:
            connection.execute("DELETE FROM regions")
            connection.execute("DELETE FROM statistics")
        assert client.get("/api/statistics").status_code == 503


def test_cors_is_restricted_to_explicit_origins(database):
    with TestClient(create_app(database, "https://example.com, http://localhost:3000")) as client:
        headers = {"Origin": "https://example.com", "Access-Control-Request-Method": "GET"}
        allowed = client.options("/api/statistics", headers=headers)
        assert allowed.status_code == 200
        assert allowed.headers["access-control-allow-origin"] == "https://example.com"
        assert "access-control-allow-credentials" not in allowed.headers
        headers["Origin"] = "https://evil.example"
        assert client.options("/api/statistics", headers=headers).status_code == 400
        headers["Origin"] = "https://example.com"
        headers["Access-Control-Request-Method"] = "POST"
        assert client.options("/api/statistics", headers=headers).status_code == 400


@pytest.mark.parametrize(
    "origin",
    ["*", "https://*.example.com", "https://example.com/path", "https://example.com?x=1",
     "http://user@example.com", "ftp://example.com", "http://example.com:bad"],
)
def test_invalid_cors_configuration_is_rejected(origin):
    with pytest.raises(ValueError):
        parse_origins(origin)


@pytest.mark.parametrize("database", ["", ":memory:"])
def test_nonpersistent_database_is_rejected(database):
    with pytest.raises(ValueError):
        create_app(database, "")

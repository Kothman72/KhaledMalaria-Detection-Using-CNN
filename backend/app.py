"""Read-only API for published malaria statistics.

Run from the repository root with ``uvicorn backend.app:app --no-access-log``.
MALARIA_DATABASE selects the SQLite file; MALARIA_CORS_ORIGINS is an
optional comma-separated list of exact browser origins.
"""

import os
import sqlite3
from contextlib import asynccontextmanager, closing
from pathlib import Path
from urllib.parse import urlsplit

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field, HttpUrl, ValidationError


SOURCE = "WHO World Malaria Report 2024"
SOURCE_URL = "https://www.who.int/teams/global-malaria-programme/reports/world-malaria-report-2024"
# The report's regional briefing attributes 94% of 2023 cases to WHO Africa:
# https://cdn.who.int/media/docs/default-source/malaria/world-malaria-reports/world-malaria-report-2024-regional-briefing-kit-eng.pdf
DEFAULT_DATABASE = Path(__file__).resolve().parent / "malaria_statistics.sqlite3"


class GlobalStatistics(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)

    cases_millions: float = Field(ge=0)
    deaths: int = Field(ge=0)
    population_at_risk_billions: float | None = Field(default=None, ge=0)


class RegionStatistics(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)

    name: str = Field(min_length=1, max_length=200)
    cases_percent: float = Field(ge=0, le=100)


class Statistics(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    year: int = Field(ge=1900, le=2100)
    source: str = Field(min_length=1, max_length=300)
    source_url: HttpUrl
    global_statistics: GlobalStatistics = Field(alias="global")
    regions: list[RegionStatistics]


def parse_origins(value: str) -> list[str]:
    """Accept only explicit HTTP(S) origins, never a wildcard or URL path."""
    origins = []
    for item in value.split(","):
        origin = item.strip()
        if not origin:
            continue
        try:
            url = urlsplit(origin)
            valid = (
                url.scheme in {"http", "https"}
                and url.hostname
                and url.username is None
                and url.password is None
                and url.path == ""
                and not url.query
                and not url.fragment
                and url.port != 0
                and not any(c.isspace() for c in origin)
                and "*" not in origin
            )
        except ValueError:
            valid = False
        if not valid:
            raise ValueError(f"Invalid CORS origin: {origin!r}")
        origins.append(origin)
    return origins


def connect(database: str) -> sqlite3.Connection:
    connection = sqlite3.connect(database, timeout=5)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database(database: str) -> None:
    with closing(connect(database)) as connection, connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS statistics (
                year INTEGER PRIMARY KEY CHECK(year BETWEEN 1900 AND 2100),
                source TEXT NOT NULL CHECK(length(source) BETWEEN 1 AND 300),
                source_url TEXT NOT NULL CHECK(length(source_url) > 0),
                cases_millions REAL NOT NULL CHECK(cases_millions >= 0),
                deaths INTEGER NOT NULL CHECK(deaths >= 0),
                population_at_risk_billions REAL CHECK(population_at_risk_billions >= 0)
            );
            CREATE TABLE IF NOT EXISTS regions (
                year INTEGER NOT NULL REFERENCES statistics(year) ON DELETE CASCADE,
                name TEXT NOT NULL CHECK(length(name) BETWEEN 1 AND 200),
                cases_percent REAL NOT NULL CHECK(cases_percent BETWEEN 0 AND 100),
                PRIMARY KEY (year, name)
            );
            """
        )
        cursor = connection.execute(
            "INSERT OR IGNORE INTO statistics VALUES (?, ?, ?, ?, ?, ?)",
            (2023, SOURCE, SOURCE_URL, 263.0, 597000, None),
        )
        if cursor.rowcount:
            connection.execute(
                "INSERT INTO regions VALUES (?, ?, ?)",
                (2023, "WHO African Region", 94.0),
            )


def create_app(database: str | None = None, cors_origins: str | None = None) -> FastAPI:
    database = database if database is not None else os.getenv("MALARIA_DATABASE", str(DEFAULT_DATABASE))
    if not database.strip() or database == ":memory:":
        raise ValueError("MALARIA_DATABASE must be a persistent SQLite file path")
    origins = parse_origins(cors_origins if cors_origins is not None else os.getenv("MALARIA_CORS_ORIGINS", ""))

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        initialize_database(database)
        yield

    app = FastAPI(title="Malaria Awareness API", lifespan=lifespan)
    if origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=origins,
            allow_credentials=False,
            allow_methods=["GET"],
            allow_headers=["Accept", "Content-Type"],
        )

    @app.get("/api/statistics", response_model=Statistics, response_model_exclude_none=True)
    def get_statistics() -> Statistics:
        try:
            with closing(connect(database)) as connection:
                connection.execute("BEGIN")
                row = connection.execute(
                    "SELECT * FROM statistics ORDER BY year DESC LIMIT 1"
                ).fetchone()
                if row is None:
                    raise HTTPException(status_code=503, detail="Statistics are unavailable")
                regions = connection.execute(
                    "SELECT name, cases_percent FROM regions WHERE year = ? ORDER BY name",
                    (row["year"],),
                ).fetchall()
            return Statistics.model_validate(
                {
                    "year": row["year"],
                    "source": row["source"],
                    "source_url": row["source_url"],
                    "global": {
                        "cases_millions": row["cases_millions"],
                        "deaths": row["deaths"],
                        "population_at_risk_billions": row["population_at_risk_billions"],
                    },
                    "regions": [dict(region) for region in regions],
                }
            )
        except (sqlite3.Error, ValidationError):
            raise HTTPException(status_code=503, detail="Statistics are unavailable") from None

    return app


app = create_app()

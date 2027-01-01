"""Test the flights load with a small sample instead of a real download."""

import zipfile
from pathlib import Path

import pytest
from helpers import query

from usa_flights.ingestion import flights as flights_module
from usa_flights.ingestion.pipeline import create_pipeline

SAMPLE_PATH = Path(__file__).parent / "fixtures" / "flights_sample.csv"
MODIFIED_AT = "2026-12-16T21:45:57+00:00"


def zip_sample(month: str, zip_path: Path) -> str:
    """Replace download_month: zip the sample instead of calling BTS."""
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.write(SAMPLE_PATH, "flights.csv")
        archive.writestr("readme.html", "")
    return MODIFIED_AT


@pytest.fixture(autouse=True)
def no_download(monkeypatch):
    """Use the sample in every test here instead of calling BTS."""
    monkeypatch.setattr(flights_module, "download_month", zip_sample)


def load(database: Path, month: str) -> None:
    create_pipeline(database).run(flights_module.flights(month), loader_file_format="parquet")


def test_every_flight_is_loaded(database):
    load(database, "2026-10")

    assert query(database, "SELECT count(*) FROM raw.flights") == [(20,)]


def test_every_column_is_text(database):
    load(database, "2026-10")

    column_types = (
        "SELECT DISTINCT data_type FROM information_schema.columns"
        " WHERE table_schema = 'raw' AND table_name = 'flights'"
    )
    assert query(database, column_types) == [("VARCHAR",)]


def test_times_keep_their_zeros(database):
    load(database, "2026-10")

    after_midnight = "SELECT dep_time FROM raw.flights WHERE dep_time < '0010' ORDER BY dep_time"
    assert query(database, after_midnight) == [("0001",), ("0003",)]


def test_blanks_become_null(database):
    load(database, "2026-10")

    cancelled = "SELECT count(*) FROM raw.flights WHERE cancelled = '1.00' AND dep_time IS NULL"
    assert query(database, cancelled) == [(4,)]


def test_loading_a_month_twice_does_not_duplicate_it(database):
    load(database, "2026-10")
    load(database, "2026-10")

    assert query(database, "SELECT count(*) FROM raw.flights") == [(20,)]


def test_loading_a_second_month_keeps_the_first(database):
    load(database, "2026-09")
    load(database, "2026-10")

    by_month = "SELECT source_month, count(*) FROM raw.flights GROUP BY ALL ORDER BY source_month"
    assert query(database, by_month) == [("2026-09", 20), ("2026-10", 20)]

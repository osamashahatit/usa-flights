"""Test the reference tables with one row each instead of real downloads."""

from pathlib import Path

import pytest
from helpers import query, write_zip

from usa_flights.ingestion import reference
from usa_flights.ingestion.pipeline import create_pipeline


@pytest.fixture(autouse=True)
def no_download(monkeypatch):
    """Use one row in every test here instead of calling BTS."""

    def zip_sample(url: str, zip_path: Path) -> None:
        write_zip(zip_path, "CODE,NAME\n007,Example\n")

    monkeypatch.setattr(reference, "download_table", zip_sample)


def test_reloading_replaces_every_table(database):
    for _ in range(2):
        create_pipeline(database).run(reference.reference_tables(), loader_file_format="parquet")

    for table in ("airports", "airlines", "aircraft_types", "aircraft_inventory"):
        assert query(database, f"SELECT code, name FROM raw.{table}") == [("007", "Example")]

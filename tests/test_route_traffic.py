"""Test the route traffic load with two rows instead of a real download."""

from pathlib import Path

import pytest
from dlt.pipeline.exceptions import PipelineStepFailed
from helpers import query, write_zip

from usa_flights.ingestion import route_traffic as route_traffic_module
from usa_flights.ingestion.pipeline import create_pipeline

SAMPLE = "SEATS,ORIGIN,CLASS\n1824.00,LGA,F\n0.00,MEM,G\n"
BY_MONTH = "SELECT source_month, count(*) FROM raw.route_traffic GROUP BY ALL ORDER BY source_month"


def zip_sample(url: str, zip_path: Path, year: str, month: str) -> None:
    """Replace download_table, and act like BTS when a month is not out yet."""
    if (year, month) == ("2026", "10"):
        raise ValueError("BTS sent no data")
    write_zip(zip_path, SAMPLE)


@pytest.fixture(autouse=True)
def no_download(monkeypatch):
    """Use the sample in every test here instead of calling BTS."""
    monkeypatch.setattr(route_traffic_module, "download_table", zip_sample)


def load(database: Path, month: str) -> None:
    data = route_traffic_module.route_traffic(month)
    create_pipeline(database).run(data, loader_file_format="parquet")


def test_reloading_a_month_does_not_duplicate_it(database):
    load(database, "2026-09")
    load(database, "2026-09")

    assert query(database, BY_MONTH) == [("2026-09", 2)]


def test_loading_a_second_month_keeps_the_first(database):
    load(database, "2026-08")
    load(database, "2026-09")

    assert query(database, BY_MONTH) == [("2026-08", 2), ("2026-09", 2)]


def test_a_failed_load_keeps_the_data_already_there(database):
    load(database, "2026-09")
    with pytest.raises(PipelineStepFailed):
        load(database, "2026-10")

    assert query(database, BY_MONTH) == [("2026-09", 2)]

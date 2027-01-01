"""Read the BTS reference tables: airports, airlines, aircraft inventory and aircraft types."""

import logging
import tempfile
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path

import dlt
import pyarrow as pa
from dlt.extract import DltResource

from usa_flights.ingestion.bts_extract import add_text_column, download_table, read_zip

logger = logging.getLogger(__name__)
FORM_URL = "https://transtats.bts.gov/DL_SelectFields.aspx"
URLS = {
    "airports": f"{FORM_URL}?gnoyr_VQ=FLL&QO_fu146_anzr=N8vn6v10",
    "airlines": f"{FORM_URL}?gnoyr_VQ=GDH&QO_fu146_anzr=N8vn6v10",
    "aircraft_types": f"{FORM_URL}?gnoyr_VQ=GDD&QO_fu146_anzr=N8vn6v10",
    "aircraft_inventory": f"{FORM_URL}?gnoyr_VQ=GEH&QO_fu146_anzr=Nv4%20Pn44vr45",
}


def reference_tables() -> list[DltResource]:
    """Return one dlt resource per table, each replacing its whole table."""
    return [
        dlt.resource(read_table(name, url), name=name, write_disposition="replace")
        for name, url in URLS.items()
    ]


def read_table(name: str, url: str) -> Iterator[pa.Table]:
    """Yield every row of one reference table."""
    with tempfile.TemporaryDirectory() as folder:
        zip_path = Path(folder) / f"{name}.zip"
        logger.info("Downloading %s", name)
        download_table(url, zip_path)
        downloaded_at = datetime.now(UTC).isoformat(timespec="seconds")
        for table in read_zip(zip_path):
            yield add_text_column(table, "source_downloaded_at", downloaded_at)

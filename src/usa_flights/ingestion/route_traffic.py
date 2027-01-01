"""Read BTS T-100 Domestic Segment (route traffic), one month at a time."""

import logging
import tempfile
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path

import dlt
import pyarrow as pa

from usa_flights.ingestion.bts_extract import add_text_column, download_table, read_zip

logger = logging.getLogger(__name__)

URL = "https://transtats.bts.gov/DL_SelectFields.aspx?gnoyr_VQ=GEE&QO_fu146_anzr=Nv4%20Pn44vr45"


@dlt.resource(
    name="route_traffic",
    write_disposition={"disposition": "merge", "strategy": "delete-insert"},
    merge_key="source_month",
)
def route_traffic(month: str) -> Iterator[pa.Table]:
    """Yield every row of route traffic in one month, written as YYYY-MM."""
    date = datetime.strptime(month, "%Y-%m")
    with tempfile.TemporaryDirectory() as folder:
        zip_path = Path(folder) / "route_traffic.zip"
        logger.info("Downloading route traffic for %s", month)
        download_table(URL, zip_path, year=str(date.year), month=str(date.month))
        downloaded_at = datetime.now(UTC).isoformat(timespec="seconds")
        logger.info("Reading route traffic for %s", month)
        for table in read_zip(zip_path):
            table = add_text_column(table, "source_month", month)
            yield add_text_column(table, "source_downloaded_at", downloaded_at)
        logger.info("Loading route_traffic for %s", month)

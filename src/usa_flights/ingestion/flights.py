"""Read BTS Marketing Carrier On-Time Performance, one month at a time."""

import logging
import tempfile
from collections.abc import Iterator
from datetime import datetime
from email.utils import parsedate_to_datetime
from pathlib import Path

import dlt
import pyarrow as pa
from dlt.sources.helpers import requests

from usa_flights.ingestion.bts_extract import add_text_column, read_zip

logger = logging.getLogger(__name__)

URL = (
    "https://transtats.bts.gov/PREZIP/"
    "On_Time_Marketing_Carrier_On_Time_Performance_Beginning_January_2018_{year}_{month}.zip"
)


@dlt.resource(
    name="flights",
    write_disposition={"disposition": "merge", "strategy": "delete-insert"},
    merge_key="source_month",
)
def flights(month: str) -> Iterator[pa.Table]:
    """Yield every flight in one month, written as YYYY-MM."""
    with tempfile.TemporaryDirectory() as folder:
        zip_path = Path(folder) / "flights.zip"
        modified_at = download_month(month, zip_path)
        yield from read_month(zip_path, month, modified_at)


def download_month(month: str, zip_path: Path) -> str:
    """Save the month's zip file and return when BTS changed it."""
    logger.info("Downloading flights for %s", month)
    date = datetime.strptime(month, "%Y-%m")
    url = URL.format(year=date.year, month=date.month)
    with requests.get(url, stream=True) as response:
        with zip_path.open("wb") as file:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                file.write(chunk)
        return parsedate_to_datetime(response.headers["Last-Modified"]).isoformat()


def read_month(zip_path: Path, month: str, modified_at: str) -> Iterator[pa.Table]:
    """Read one month of flights and mark which month and BTS version they came from."""
    logger.info("Reading flights for %s", month)
    for table in read_zip(zip_path):
        table = add_text_column(table, "source_month", month)
        yield add_text_column(table, "source_modified_at", modified_at)
    logger.info("Loading flights for %s", month)

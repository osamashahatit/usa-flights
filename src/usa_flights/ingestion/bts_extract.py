"""Shared code for extracting data from BTS."""

import zipfile
from collections.abc import Iterator
from pathlib import Path

import pyarrow as pa
import pyarrow.csv as csv
from bs4 import BeautifulSoup
from dlt.sources.helpers import requests


def download_table(url: str, zip_path: Path, year: str = "All", month: str = "All") -> None:
    """Fill in a BTS download form, with every column selected, and save the zip file."""
    page = requests.get(url)
    answers = read_form(page.text) | {
        "cboGeography": "All",
        "cboYear": year,
        "cboPeriod": month,
        "btnDownload": "Download",
    }
    response = requests.post(url, data=answers)
    zip_path.write_bytes(response.content)
    # BTS answers with a normal web page when it has no data, so check what arrived.
    if not zipfile.is_zipfile(zip_path):
        raise ValueError(f"BTS sent no data for year {year}, month {month}: {url}")


def read_form(html: str) -> dict[str, str]:
    """Return the form's hidden values and a tick for every column."""
    form = BeautifulSoup(html, "html.parser").find("form", id="form1")
    if form is None:
        raise ValueError("BTS did not return a download form")
    hidden = {field["name"]: field.get("value", "") for field in form.select("[type=hidden]")}
    boxes = [box["name"] for box in form.select("[type=checkbox]")]
    # Names that start with chk are page options, such as "select all", not columns.
    columns = {name: "on" for name in boxes if not name.startswith("chk")}
    return hidden | columns


def read_zip(zip_path: Path) -> Iterator[pa.Table]:
    """Read the CSV inside a BTS zip in chunks, with every column as text."""
    with zipfile.ZipFile(zip_path) as archive:
        [csv_name] = [name for name in archive.namelist() if name.endswith(".csv")]
        with archive.open(csv_name) as file:
            reader = csv.open_csv(
                file,
                read_options=csv.ReadOptions(block_size=16 * 1024 * 1024),
                convert_options=csv.ConvertOptions(
                    default_column_type=pa.string(),
                    strings_can_be_null=True,
                    null_values=[""],
                ),
            )
            for batch in reader:
                table = pa.Table.from_batches([batch])
                # Some BTS files end each line with a comma, which creates an empty unnamed column.
                if "" in table.column_names:
                    table = table.drop_columns([""])
                yield table


def add_text_column(table: pa.Table, name: str, value: str) -> pa.Table:
    """Add a column that holds the same text on every row."""
    field = pa.field(name, pa.string(), nullable=False)
    return table.append_column(field, pa.repeat(value, table.num_rows))

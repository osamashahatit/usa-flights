"""Small functions that several test files use."""

import zipfile
from pathlib import Path

import duckdb


def query(database: Path, sql: str) -> list[tuple]:
    """Run SQL on a test database and return the rows."""
    with duckdb.connect(str(database), read_only=True) as connection:
        return connection.sql(sql).fetchall()


def write_zip(zip_path: Path, csv_text: str) -> None:
    """Create a zip with one CSV inside, like the ones BTS sends."""
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("table.csv", csv_text)

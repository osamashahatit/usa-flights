"""Load BTS data into DuckDB from the command line."""

import argparse
import logging
import os
from datetime import datetime
from pathlib import Path

import dlt
from rich.console import Console
from rich.highlighter import NullHighlighter
from rich.logging import RichHandler

from usa_flights.ingestion.flights import flights
from usa_flights.ingestion.reference import reference_tables
from usa_flights.ingestion.route_traffic import route_traffic

DATABASE_PATH = Path(os.environ.get("DESTINATION__DUCKDB__CREDENTIALS", "data/usa_flights.duckdb"))


def create_pipeline(database_path: Path = DATABASE_PATH) -> dlt.Pipeline:
    """Create the dlt pipeline that writes to the raw schema in DuckDB."""
    database_path.parent.mkdir(parents=True, exist_ok=True)
    return dlt.pipeline(
        pipeline_name="usa_flights",
        destination=dlt.destinations.duckdb(str(database_path)),
        dataset_name="raw",
    )


def parse_month(text: str) -> str:
    """Check that the month is real and write it as YYYY-MM, so 2026-9 becomes 2026-09."""
    return datetime.strptime(text, "%Y-%m").strftime("%Y-%m")


def main() -> None:
    parser = argparse.ArgumentParser(description="Load BTS data into DuckDB.")
    tables = parser.add_subparsers(dest="table", required=True)
    tables.add_parser("reference")
    for name in ("flights", "route_traffic"):
        tables.add_parser(name).add_argument(
            "month",
            type=parse_month,
            help="Written as YYYY-MM",
        )
    args = parser.parse_args()

    match args.table:
        case "flights":
            data = flights(args.month)
        case "route_traffic":
            data = route_traffic(args.month)
        case "reference":
            data = reference_tables()

    console = Console()
    logging.basicConfig(
        level=logging.INFO,
        format="%(message)s",
        datefmt="%H:%M:%S",
        handlers=[RichHandler(console=console, show_path=False, highlighter=NullHighlighter())],
    )

    pipeline = create_pipeline()
    with console.status("Working"):
        pipeline.run(data, loader_file_format="parquet")
    for table, row_count in pipeline.last_trace.last_normalize_info.row_counts.items():
        if not table.startswith("_dlt"):
            print(f"Loaded {row_count:,} rows into {table}.")


if __name__ == "__main__":
    main()

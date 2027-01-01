"""Test the month that is typed on the command line."""

import pytest

from usa_flights.ingestion.pipeline import parse_month


def test_a_month_is_always_written_with_two_digits():
    assert parse_month("2026-9") == "2026-09"


def test_a_month_that_does_not_exist_is_rejected():
    with pytest.raises(ValueError):
        parse_month("2026-13")

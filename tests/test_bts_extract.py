"""Test the shared BTS code without calling BTS."""

import zipfile
from types import SimpleNamespace

import pytest

from usa_flights.ingestion import bts_extract

FORM = """
<form id="form1">
  <input type="hidden" name="__VIEWSTATE" value="abc">
  <input type="checkbox" name="chkAllVars">
  <input type="checkbox" name="SEATS">
  <input type="checkbox" name="PASSENGERS">
</form>
"""


def test_hidden_values_are_kept():
    assert bts_extract.read_form(FORM)["__VIEWSTATE"] == "abc"


def test_every_column_is_ticked():
    answers = bts_extract.read_form(FORM)

    assert answers["SEATS"] == answers["PASSENGERS"] == "on"


def test_page_options_are_left_out():
    assert "chkAllVars" not in bts_extract.read_form(FORM)


def test_a_page_without_the_form_is_rejected():
    with pytest.raises(ValueError, match="did not return a download form"):
        bts_extract.read_form("<p>Welcome to BTS</p>")


def test_a_reply_that_is_not_a_zip_is_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr(bts_extract.requests, "get", lambda url: SimpleNamespace(text=FORM))
    monkeypatch.setattr(
        bts_extract.requests, "post", lambda url, data: SimpleNamespace(content=b"<html></html>")
    )

    with pytest.raises(ValueError, match="BTS sent no data for year 2026, month 10"):
        bts_extract.download_table("https://bts.example", tmp_path / "t.zip", "2026", "10")


def test_a_zip_with_two_csv_files_is_rejected(tmp_path):
    zip_path = tmp_path / "two.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        archive.writestr("first.csv", "SEATS\n76\n")
        archive.writestr("second.csv", "SEATS\n76\n")

    with pytest.raises(ValueError, match="too many values"):
        list(bts_extract.read_zip(zip_path))

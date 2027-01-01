"""Setup that pytest shares with every test file."""

import pytest


@pytest.fixture
def database(tmp_path, monkeypatch):
    """Give each test its own empty database and dlt folder."""
    monkeypatch.setenv("DLT_DATA_DIR", str(tmp_path / "dlt"))
    monkeypatch.setenv("RUNTIME__DLTHUB_TELEMETRY", "false")
    return tmp_path / "test.duckdb"

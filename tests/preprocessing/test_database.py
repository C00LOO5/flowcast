"""Tests for DuckDB resource management."""

from pathlib import Path

import duckdb
import pytest

from flowcast.preprocessing.database import preprocessing_connection
from flowcast.preprocessing.settings import PreprocessingSettings


@pytest.fixture
def settings(tmp_path):
    return PreprocessingSettings(
        temp_dir=tmp_path / "tmp",
        memory_limit="512MB",
        threads=2,
    )


def test_connection_executes_queries(settings):
    with preprocessing_connection(settings) as con:
        result = con.execute("SELECT 42").fetchone()

    assert result == (42,)


def test_connection_applies_configuration(settings):
    with preprocessing_connection(settings) as con:
        threads = con.execute("SELECT current_setting('threads')").fetchone()[0]

        temp_directory = con.execute("SELECT current_setting('temp_directory')").fetchone()[0]

        assert threads == settings.threads

        assert Path(temp_directory).resolve().parent == settings.temp_dir.resolve()


def test_connection_is_closed(settings):
    with preprocessing_connection(settings) as con:
        assert con.execute("SELECT 1").fetchone() == (1,)

    with pytest.raises(duckdb.ConnectionException):
        con.execute("SELECT 1")


def test_temporary_directory_cleanup(settings):
    with preprocessing_connection(settings):
        directories = list(settings.temp_dir.iterdir())

        assert len(directories) == 1
        assert directories[0].is_dir()

    assert list(settings.temp_dir.iterdir()) == []


def test_cleanup_after_exception(settings):
    with (
        pytest.raises(RuntimeError, match="Processing failed"),
        preprocessing_connection(settings),
    ):
        raise RuntimeError("Processing failed")

    assert list(settings.temp_dir.iterdir()) == []

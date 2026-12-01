"""DuckDB connection and resource management."""

import logging
from collections.abc import Iterator
from contextlib import contextmanager
from tempfile import TemporaryDirectory

import duckdb

from flowcast.preprocessing.settings import PreprocessingSettings

logger = logging.getLogger(__name__)


@contextmanager
def preprocessing_connection(
    settings: PreprocessingSettings,
) -> Iterator[duckdb.DuckDBPyConnection]:
    """Create a managed DuckDB connection for preprocessing."""

    settings.temp_dir.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory(
        prefix="flowcast-",
        dir=settings.temp_dir,
    ) as temporary_directory:
        connection = duckdb.connect(
            database=":memory:",
            config={
                "memory_limit": settings.memory_limit,
                "threads": str(settings.threads),
                "temp_directory": temporary_directory,
            },
        )

        try:
            logger.info(
                "DuckDB initialized with memory limit %s and %d threads.",
                settings.memory_limit,
                settings.threads,
            )

            yield connection

        finally:
            connection.close()
            logger.debug("DuckDB connection closed.")

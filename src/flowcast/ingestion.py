import logging
import time
from collections.abc import Callable
from pathlib import Path

import requests

from flowcast.config import (
    DOWNLOAD_CHUNK_SIZE,
    DOWNLOAD_MAX_ATTEMPTS,
    DOWNLOAD_RETRY_DELAY,
    DOWNLOAD_TIMEOUT,
    RAW_DATA_DIR,
    RETRYABLE_HTTP_STATUS_CODES,
    TAXI_ZONE_LOOKUP_FILENAME,
    TAXI_ZONE_LOOKUP_URL,
    TLC_BASE_URL,
)
from flowcast.validation import validate_trip_data, validate_zone_lookup

logger = logging.getLogger(__name__)


def build_trip_filename(year: int, month: int) -> str:
    """Generate the filename for a monthly Yellow Taxi dataset."""

    if year < 2009:
        raise ValueError("Year must be 2009 or later.")

    if not 1 <= month <= 12:
        raise ValueError("Month must be between 1 and 12.")

    return f"yellow_tripdata_{year}-{month:02d}.parquet"


def build_trip_url(year: int, month: int) -> str:
    """Generate the download URL for a monthly Yellow Taxi dataset."""

    filename = build_trip_filename(year, month)

    return f"{TLC_BASE_URL}/{filename}"


def is_retryable_error(
    error: requests.exceptions.RequestException,
) -> bool:
    """Determine whether a failed request should be retried."""

    if isinstance(error, requests.exceptions.SSLError):
        return False

    if isinstance(error, requests.exceptions.HTTPError):
        return (
            error.response is not None and error.response.status_code in RETRYABLE_HTTP_STATUS_CODES
        )

    return isinstance(
        error,
        (
            requests.exceptions.ConnectionError,
            requests.exceptions.Timeout,
            requests.exceptions.ChunkedEncodingError,
        ),
    )


def _download_once(
    url: str,
    destination: Path,
    validator: Callable[[Path], object] | None = None,
) -> None:
    """Perform a single streaming download attempt."""

    temporary_path = destination.with_suffix(destination.suffix + ".part")

    try:
        with requests.get(
            url,
            stream=True,
            timeout=DOWNLOAD_TIMEOUT,
        ) as response:
            response.raise_for_status()

            with temporary_path.open("wb") as file:
                for chunk in response.iter_content(chunk_size=DOWNLOAD_CHUNK_SIZE):
                    if chunk:
                        file.write(chunk)

        if validator is not None:
            validator(temporary_path)

        temporary_path.replace(destination)

    finally:
        temporary_path.unlink(missing_ok=True)


def download_file(
    url: str,
    destination: Path,
    *,
    overwrite: bool = False,
    max_attempts: int = DOWNLOAD_MAX_ATTEMPTS,
    validator: Callable[[Path], object] | None = None,
) -> Path:
    """Download a remote file with automatic retries."""

    if max_attempts < 1:
        raise ValueError("Maximum attempts must be at least 1.")

    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)

    if destination.exists() and not overwrite:
        if validator is not None:
            validator(destination)

        logger.info("File already exists: %s", destination.name)
        return destination

    for attempt in range(1, max_attempts + 1):
        logger.info(
            "Downloading %s (attempt %d/%d)",
            destination.name,
            attempt,
            max_attempts,
        )

        try:
            _download_once(url, destination, validator)

        except requests.exceptions.RequestException as error:
            if not is_retryable_error(error) or attempt == max_attempts:
                logger.error(
                    "Download failed for %s: %s",
                    destination.name,
                    error,
                )
                raise

            delay = DOWNLOAD_RETRY_DELAY * 2 ** (attempt - 1)

            logger.warning(
                "Attempt %d failed: %s. Retrying in %d seconds.",
                attempt,
                error,
                delay,
            )

            time.sleep(delay)

        else:
            logger.info(
                "Download completed: %s",
                destination.name,
            )

            return destination

    raise RuntimeError("Download attempts unexpectedly exhausted.")


def download_trip_data(
    year: int,
    month: int,
    *,
    output_dir: Path = RAW_DATA_DIR,
    overwrite: bool = False,
) -> Path:
    """Download and validate monthly Yellow Taxi trip records."""

    filename = build_trip_filename(year, month)
    url = build_trip_url(year, month)

    destination = Path(output_dir) / filename

    return download_file(
        url,
        destination,
        overwrite=overwrite,
        validator=validate_trip_data,
    )


def download_zone_lookup(
    *,
    output_dir: Path = RAW_DATA_DIR,
    overwrite: bool = False,
) -> Path:
    """Download and validate the official taxi zone lookup."""

    destination = Path(output_dir) / TAXI_ZONE_LOOKUP_FILENAME

    return download_file(
        TAXI_ZONE_LOOKUP_URL,
        destination,
        overwrite=overwrite,
        validator=validate_zone_lookup,
    )

from pathlib import Path

import requests

from flowcast.config import (
    DOWNLOAD_CHUNK_SIZE,
    DOWNLOAD_TIMEOUT,
    RAW_DATA_DIR,
    TLC_BASE_URL,
)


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


def download_file(
    url: str,
    destination: Path,
    *,
    overwrite: bool = False,
) -> Path:
    """Download a remote file to a local destination."""

    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)

    if destination.exists() and not overwrite:
        print(f"File already exists: {destination.name}")
        return destination

    temporary_path = destination.with_suffix(destination.suffix + ".part")

    print(f"Downloading: {url}")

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

        temporary_path.replace(destination)

    finally:
        temporary_path.unlink(missing_ok=True)

    print(f"Download completed: {destination.name}")

    return destination


def download_trip_data(
    year: int,
    month: int,
    *,
    output_dir: Path = RAW_DATA_DIR,
    overwrite: bool = False,
) -> Path:
    """Download monthly Yellow Taxi trip records."""

    filename = build_trip_filename(year, month)
    url = build_trip_url(year, month)

    destination = Path(output_dir) / filename

    return download_file(
        url,
        destination,
        overwrite=overwrite,
    )

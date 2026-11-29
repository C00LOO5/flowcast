from flowcast.config import TLC_BASE_URL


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

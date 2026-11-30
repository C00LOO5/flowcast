from datetime import datetime
from unittest.mock import MagicMock, patch

import pyarrow as pa
import pyarrow.parquet as pq

from flowcast.ingestion import download_trip_data
from flowcast.validation import validate_trip_data


def test_complete_ingestion_pipeline(tmp_path):
    """Test downloading and validating a real Parquet dataset."""

    table = pa.table(
        {
            "tpep_pickup_datetime": [
                datetime(2025, 1, 1, 10, 0),
                datetime(2025, 1, 1, 11, 0),
            ],
            "tpep_dropoff_datetime": [
                datetime(2025, 1, 1, 10, 15),
                datetime(2025, 1, 1, 11, 20),
            ],
            "PULocationID": [161, 237],
            "DOLocationID": [237, 161],
        }
    )

    buffer = pa.BufferOutputStream()
    pq.write_table(table, buffer)

    parquet_bytes = buffer.getvalue().to_pybytes()

    response = MagicMock()
    response.iter_content.return_value = [
        parquet_bytes[:100],
        parquet_bytes[100:],
    ]

    with patch("flowcast.ingestion.requests.get") as mock_get:
        mock_get.return_value.__enter__.return_value = response

        path = download_trip_data(
            2025,
            1,
            output_dir=tmp_path,
        )

    assert path.exists()
    assert path.name == "yellow_tripdata_2025-01.parquet"

    result = validate_trip_data(path)

    assert result.num_rows == 2
    assert result.num_columns == 4

    downloaded_table = pq.read_table(path)

    assert downloaded_table.equals(table)
    assert not path.with_suffix(".parquet.part").exists()

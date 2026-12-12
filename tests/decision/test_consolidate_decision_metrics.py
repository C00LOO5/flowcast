import csv
import json

import pytest

from scripts.consolidate_decision_metrics import consolidate_metrics, load_boroughs


@pytest.fixture
def lookup(tmp_path):
    # Representative TLC IDs, with a noncontiguous Manhattan and Brooklyn.
    assignments = {
        1: "EWR",
        2: "Queens",
        3: "Bronx",
        4: "Manhattan",
        5: "Staten Island",
        11: "Brooklyn",
        12: "Manhattan",
        256: "Brooklyn",
        263: "Manhattan",
        264: "Unknown",
        265: "N/A",
    }
    path = tmp_path / "taxi_zone_lookup.csv"
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["LocationID", "Borough"])
        for zone in range(265, 0, -1):
            writer.writerow([zone, assignments.get(zone, "Queens")])
    return path


def test_consolidation_uses_tlc_ids_and_reconciles(lookup, tmp_path):
    actual = [0] * 263
    served = [0] * 263
    for zone, count in {1: 2, 2: 4, 3: 6, 4: 8, 5: 10, 11: 12, 12: 14, 256: 16, 263: 18}.items():
        actual[zone - 1] = count
        served[zone - 1] = count // 2
    totals = dict(
        epochs=1,
        served=45,
        actual=90,
        unserved=45,
        unused=0,
        capacity=45,
        adjustment=0,
        cost=[0, 1],
        utility=[45, 1],
        planning=[45, 1],
    )
    record = dict(
        group="D00",
        totals={"primary:P01": totals},
        geography={"primary:P01": dict(actual=actual, served=served)},
        epoch_metrics={},
        independent_objectives=1,
        reference=[],
    )
    metrics = tmp_path / "metrics"
    metrics.mkdir()
    (metrics / "D00.json").write_text(json.dumps(record), encoding="utf-8")
    result = consolidate_metrics(metric_dirs=[metrics], publication_root=tmp_path, reference=lookup)
    boroughs = result["borough_service"]["primary:P01"]
    assert boroughs == {
        "Bronx": {"actual": 6, "served": 3},
        "Brooklyn": {"actual": 28, "served": 14},
        "EWR": {"actual": 2, "served": 1},
        "Manhattan": {"actual": 40, "served": 20},
        "Queens": {"actual": 4, "served": 2},
        "Staten Island": {"actual": 10, "served": 5},
    }
    assert result["d00_primary"]["primary:P01"]["coverage"] == "1/2"
    assert set(load_boroughs(lookup)) == set(range(1, 264))


@pytest.mark.parametrize(
    ("before", "after", "message"),
    [
        ("263,Manhattan", "4,Manhattan", "Duplicate LocationID"),
        ("263,Manhattan\n", "", "missing"),
        ("1,EWR\n", "1,Queens\n", "Newark Airport"),
    ],
)
def test_rejects_invalid_tlc_geography(lookup, before, after, message):
    lookup.write_text(lookup.read_text(encoding="utf-8").replace(before, after), encoding="utf-8")
    with pytest.raises(ValueError, match=message):
        load_boroughs(lookup)

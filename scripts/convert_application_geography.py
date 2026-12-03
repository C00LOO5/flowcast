"""Validate official geometry and derive local GeoJSON without repair/simplification."""

import csv
import hashlib
import io
import json
import zipfile
from importlib.metadata import version
from pathlib import Path

import pyproj
import shapefile
from shapely.geometry import mapping, shape
from shapely.ops import transform
from shapely.validation import explain_validity

ROOT = Path(__file__).resolve().parents[1]


def convert():
    directory = ROOT / "data/reference/taxi-zones-v1"
    acquisition = json.loads((directory / "acquisition.json").read_text())
    source = directory / "source.bin"
    assert hashlib.sha256(source.read_bytes()).hexdigest() == acquisition["sha256"]
    if (directory / "manifest.json").exists():
        raise FileExistsError("Completed geometry already exists")
    with zipfile.ZipFile(source) as archive:
        base = "taxi_zones/taxi_zones"
        wkt = archive.read(base + ".prj").decode()
        reader = shapefile.Reader(
            shp=io.BytesIO(archive.read(base + ".shp")),
            shx=io.BytesIO(archive.read(base + ".shx")),
            dbf=io.BytesIO(archive.read(base + ".dbf")),
        )
        pyproj.network.set_network_enabled(False)
        crs = pyproj.CRS.from_wkt(wkt)
        transformer = pyproj.Transformer.from_crs(crs, 4326, always_xy=True, allow_ballpark=False)
        with (ROOT / "data/raw/taxi_zone_lookup.csv").open(encoding="utf-8-sig") as file:
            lookup = {int(row["LocationID"]): row for row in csv.DictReader(file)}
        features, invalid, differences = [], [], []
        ids = []
        for item in reader.iterShapeRecords():
            row = item.record.as_dict()
            zone = int(row["LocationID"])
            ids.append(zone)
            geometry = shape(item.shape.__geo_interface__)
            converted = transform(transformer.transform, geometry)
            if (
                not geometry.is_valid
                or not converted.is_valid
                or converted.is_empty
                or converted.geom_type not in ("Polygon", "MultiPolygon")
            ):
                invalid.append(
                    {
                        "zone_id": zone,
                        "source": explain_validity(geometry),
                        "derived": explain_validity(converted),
                    }
                )
            if row["borough"] != lookup[zone]["Borough"]:
                differences.append(
                    {
                        "zone_id": zone,
                        "source_borough": row["borough"],
                        "lookup_borough": lookup[zone]["Borough"],
                    }
                )
            features.append(
                {
                    "type": "Feature",
                    "id": zone,
                    "geometry": mapping(converted),
                    "properties": {
                        "zone_id": zone,
                        "zone_name": lookup[zone]["Zone"],
                        "borough": lookup[zone]["Borough"],
                    },
                }
            )
        report = {
            "feature_count": len(ids),
            "missing_ids": sorted(set(range(1, 264)) - set(ids)),
            "unexpected_ids": sorted(set(ids) - set(range(1, 264))),
            "duplicate_ids": sorted({v for v in ids if ids.count(v) > 1}),
            "invalid_geometries": invalid,
            "attribute_differences": differences,
            "source_crs_wkt": wkt,
            "source_crs_authority": crs.to_authority(),
            "target_crs": "WGS84 longitude/latitude (CRS84 GeoJSON order)",
            "transform_description": transformer.description,
            "transform_accuracy_metres": transformer.accuracy,
            "network_grids": False,
            "simplification": None,
            "repair": None,
            "versions": {n: version(n) for n in ("pyshp", "pyproj", "shapely")},
        }
    (directory / "conversion-report.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    if any(
        report[k] for k in ("missing_ids", "unexpected_ids", "duplicate_ids", "invalid_geometries")
    ):
        raise ValueError("Material geometry discrepancy; owner input required")
    for feature in features:
        bounds = shape(feature["geometry"]).bounds
        if not (-75 < bounds[0] <= bounds[2] < -73 and 40 < bounds[1] <= bounds[3] < 42):
            raise ValueError("Unexpected NYC/Newark coordinate bounds")
    (directory / "zones.geojson").write_text(
        json.dumps(
            {"type": "FeatureCollection", "features": sorted(features, key=lambda f: f["id"])},
            separators=(",", ":"),
        ),
        encoding="utf-8",
    )
    files = [p for p in directory.iterdir() if p.is_file()]
    manifest = {
        "version": "phase05-geography-v1",
        "geometry_version": "taxi-zones-v1",
        "acquisition": acquisition,
        "conversion": report,
        "artifact_hashes": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
    }
    (directory / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    convert()

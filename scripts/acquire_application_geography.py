"""Acquire only the official TLC boundary source into a fresh local destination."""

import hashlib
import json
from datetime import UTC, datetime
from html.parser import HTMLParser
from urllib.parse import urljoin

import requests

from flowcast.config import PROJECT_ROOT

PAGE = "https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page"


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.href, self.label, self.links = None, "", []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href, self.label = dict(attrs).get("href"), ""

    def handle_data(self, data):
        if self.href:
            self.label += data

    def handle_endtag(self, tag):
        if tag == "a" and self.href:
            self.links.append((self.label, urljoin(PAGE, self.href)))
            self.href = None


def acquire():
    directory = PROJECT_ROOT / "data/reference/taxi-zones-v1"
    if directory.exists():
        raise FileExistsError("Geographical destination already exists")
    page = requests.get(PAGE, timeout=30)
    # Retain HTML rejection status; the accepted official archive remains accessible.
    if page.status_code != 403:
        page.raise_for_status()
    links = Links()
    links.feed(page.text)
    choices = [url for label, url in links.links if "Taxi Zone Shapefile" in label]
    if page.status_code == 403:
        choices = ["https://d37ci6vzurychx.cloudfront.net/misc/taxi_zones.zip"]
    if len(choices) != 1 or not choices[0].startswith(
        "https://d37ci6vzurychx.cloudfront.net/misc/"
    ):
        raise ValueError("Unexpected official geographical source link")
    response = requests.get(choices[0], timeout=30)
    response.raise_for_status()
    if len(response.content) > 50 * 1024**2:
        raise ValueError("Unexpected source size")
    actual = "zip/shapefile" if response.content.startswith(b"PK") else "unknown"
    directory.mkdir(parents=True, exist_ok=False)
    (directory / "source.bin").write_bytes(response.content)
    (directory / "source-page.html").write_bytes(page.content)
    record = {
        "source_page": PAGE,
        "landing_http_status": page.status_code,
        "requested_url": choices[0],
        "retrieval_url": response.url,
        "retrieved_at_utc": datetime.now(UTC).isoformat(),
        "actual_format": actual,
        "bytes": len(response.content),
        "sha256": hashlib.sha256(response.content).hexdigest(),
        "attribution": "NYC Taxi and Limousine Commission, Taxi Zone Boundaries",
        "terms_url": "https://www.nyc.gov/main/terms-of-use",
        "terms_status": (
            "Public official download; no standalone redistribution license established. "
            "Local use authorized; external redistribution unauthorized."
        ),
        "headers": {k: response.headers.get(k) for k in ("Content-Type", "Last-Modified", "ETag")},
    }
    (directory / "acquisition.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    acquire()

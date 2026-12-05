"""Logical resource inventories must stay fresh and never follow retained links."""

import os

import pytest
from flowcast_app.operations.resources import size


def test_nested_inventory_recounts_growth_and_missing_roots(tmp_path):
    root = tmp_path / "counted"
    nested = root / "nested"
    nested.mkdir(parents=True)
    (root / "empty").write_bytes(b"")
    (root / "first").write_bytes(b"abc")
    (nested / "second").write_bytes(b"defgh")
    assert size(root) == 8
    (nested / "second").write_bytes(b"grown value")
    assert size(root) == 14
    assert size(tmp_path / "absent") == 0
    assert size(root / "first") == 0


@pytest.mark.parametrize("directory", [False, True])
def test_inventory_does_not_follow_links_outside_counted_tree(tmp_path, directory):
    root = tmp_path / "counted"
    root.mkdir()
    (root / "kept").write_bytes(b"abc")
    outside = tmp_path / "outside"
    if directory:
        outside.mkdir()
        (outside / "excluded").write_bytes(b"must not be counted")
    else:
        outside.write_bytes(b"must not be counted")
    try:
        (root / "link").symlink_to(outside, target_is_directory=directory)
    except OSError as exc:
        pytest.skip(f"Host does not permit test symlink creation: {exc}")
    assert size(root) == 3


def test_inventory_handles_directory_disappearing_during_scan(tmp_path, monkeypatch):
    real_scan = os.scandir
    vanished = tmp_path / "vanished"
    vanished.mkdir()
    (tmp_path / "kept").write_bytes(b"abc")

    def scan(path):
        if os.fspath(path) == os.fspath(vanished):
            raise FileNotFoundError("Directory disappeared after enumeration")
        return real_scan(path)

    monkeypatch.setattr(os, "scandir", scan)
    assert size(tmp_path) == 3

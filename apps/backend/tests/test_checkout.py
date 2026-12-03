import hashlib
import subprocess

from flowcast.config import PROJECT_ROOT


def test_accepted_lock_and_exact_checkout(tmp_path):
    blob = subprocess.check_output(["git", "-C", str(PROJECT_ROOT), "show", "HEAD:uv.lock"])
    expected = "7a03a5d039077017e62da1d550ffe7fd0a21733acc063969a7174bfb29e71555"
    assert hashlib.sha256(blob).hexdigest() == expected
    assert hashlib.sha256((PROJECT_ROOT / "uv.lock").read_bytes()).hexdigest() == expected
    (tmp_path / "uv.lock").write_bytes(blob)
    (tmp_path / ".gitattributes").write_bytes((PROJECT_ROOT / ".gitattributes").read_bytes())

    def git(*args):
        return subprocess.check_output(
            ["git", "-C", str(tmp_path), *args], stderr=subprocess.STDOUT
        )

    git("init")
    git("add", "uv.lock", ".gitattributes")
    for setting in ("true", "false", "input"):
        git("config", "core.autocrlf", setting)
        (tmp_path / "uv.lock").write_bytes(b"synthetic changed working bytes")
        git("checkout-index", "--force", "--all")
        assert hashlib.sha256((tmp_path / "uv.lock").read_bytes()).hexdigest() == expected

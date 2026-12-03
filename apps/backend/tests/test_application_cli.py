import json
from types import SimpleNamespace

import pytest
from flowcast_app.__main__ import main


def test_verify_exit_and_config(tmp_path, monkeypatch, capsys):
    config = tmp_path / "config.json"
    config.write_text(json.dumps({"workspace": str(tmp_path)}))
    status = {"status": "ready"}
    closed = []
    monkeypatch.setattr(
        "flowcast_app.__main__.Catalog", lambda s: SimpleNamespace(identity="catalog")
    )
    monkeypatch.setattr(
        "flowcast_app.service.Services",
        lambda s: SimpleNamespace(readiness=lambda: status, close=lambda: closed.append(True)),
    )
    monkeypatch.setattr("sys.argv", ["flowcast_app", "verify", "--config", str(config)])
    assert main() == 0 and closed
    assert json.loads(capsys.readouterr().out)["status"] == "ready"
    status["status"] = "not_ready"
    assert main() == 1


def test_import_requires_explicit_source(monkeypatch):
    monkeypatch.setattr(
        "flowcast_app.__main__.Catalog", lambda s: SimpleNamespace(identity="catalog")
    )
    monkeypatch.setattr("sys.argv", ["flowcast_app", "import"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2


def test_serve_is_single_loopback_worker(monkeypatch):
    seen = {}
    monkeypatch.setattr("uvicorn.run", lambda app, **kwargs: seen.update(kwargs))
    monkeypatch.setattr("flowcast_app.http.create_app", lambda settings: object())
    monkeypatch.setattr("sys.argv", ["flowcast_app", "serve", "--port", "8123"])
    main()
    assert seen == {"host": "127.0.0.1", "port": 8123, "workers": 1}

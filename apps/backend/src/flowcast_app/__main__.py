"""Local verification/import and loopback serving commands."""

import argparse
import json
import logging
from pathlib import Path

from flowcast_app.catalog import Catalog
from flowcast_app.config import Settings


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["verify", "import", "serve"])
    parser.add_argument("--workspace", type=Path)
    parser.add_argument("--source-workspace", type=Path)
    parser.add_argument("--catalog", type=Path)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    values = json.loads(args.config.read_text(encoding="utf-8")) if args.config else {}
    values.update(
        {
            k: v
            for k, v in {"workspace": args.workspace, "catalog_path": args.catalog}.items()
            if v is not None
        }
    )
    if args.command == "serve" and "operations_origins" not in values:
        values["operations_origins"] = [f"http://127.0.0.1:{args.port}"]
    settings = Settings.model_validate(values)
    if args.command == "serve":
        import uvicorn

        from flowcast_app.http import create_app

        logging.basicConfig(level=logging.INFO, format="%(message)s")

        uvicorn.run(create_app(settings), host="127.0.0.1", port=args.port, workers=1)
    else:
        catalog = Catalog(settings)
        if args.command == "import":
            if args.source_workspace is None:
                parser.error("--source-workspace required for import")
            result = catalog.import_local(args.source_workspace)
        else:
            from flowcast_app.service import Services

            services = Services(settings)
            result = {"catalog_sha256": catalog.identity, **services.readiness()}
            services.close()
        print(json.dumps(result, indent=2))
        return 0 if args.command == "import" or result.get("status") == "ready" else 1


if __name__ == "__main__":
    raise SystemExit(main())

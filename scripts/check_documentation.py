"""Documentation link, DST calendar arithmetic, equation, and whitespace checks."""

import argparse
import json
import re
import subprocess
from datetime import datetime
from fractions import Fraction
from pathlib import Path
from urllib.parse import unquote
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]


def check_documentation(output: Path | None = None) -> dict:
    """Validate relative Markdown links, calendar identities, equations, and whitespace."""
    tracked = subprocess.check_output(["git", "ls-files", "*.md"], cwd=ROOT, text=True).splitlines()
    untracked = subprocess.check_output(
        ["git", "ls-files", "--others", "--exclude-standard", "docs"],
        cwd=ROOT,
        text=True,
    ).splitlines()
    files = sorted(set(tracked + [p for p in untracked if p.endswith(".md")]))
    bad = []
    links = 0
    for name in files:
        path = ROOT / name
        contents = path.read_text(encoding="utf-8")
        for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", contents):
            target = target.strip().strip("<>")
            if target.startswith(("http:", "https:", "mailto:", "#")):
                continue
            target = unquote(target.split("#", 1)[0])
            if not target:
                continue
            links += 1
            if not (path.parent / target).exists():
                bad.append({"document": name, "target": target})

    zone = ZoneInfo("America/New_York")
    utc = ZoneInfo("UTC")

    def hours(start: str, end: str) -> int:
        a = datetime.fromisoformat(start).replace(tzinfo=zone).astimezone(utc)
        b = datetime.fromisoformat(end).replace(tzinfo=zone).astimezone(utc)
        return int((b - a).total_seconds() // 3600)

    checks = {
        "final_hours": hours("2026-01-01", "2026-04-01") == 2159,
        "development_hours": hours("2025-11-03", "2025-11-10") == 168,
        "autumn_hours": hours("2025-11-02", "2025-11-03") == 25,
        "sensitivity_hours": sum(
            hours(a, b)
            for a, b in [
                ("2026-01-05", "2026-01-12"),
                ("2026-02-02", "2026-02-09"),
                ("2026-03-02", "2026-03-09"),
            ]
        )
        == 503,
        "zone_hour_keys": 2159 * 263 == 567817,
        "specialized_calls": 4 * 2159 + 2 * 7 * 503 + 503 + 2159 == 18340,
        "physical_epochs": 7 * 2159 + 5 * 7 * 503 + 503 + 2159 == 35380,
        "physical_rows": 35380 * 263 == 9304940,
        "real_reference_calls": 460 + 96 + 16 + 42 + 3 + 115 == 732,
        "whitespace": subprocess.run(
            ["git", "diff", "--check"], cwd=ROOT, capture_output=True
        ).returncode
        == 0,
        "staged_whitespace": subprocess.run(
            ["git", "diff", "--cached", "--check"], cwd=ROOT, capture_output=True
        ).returncode
        == 0,
        "relative_links": not bad,
    }

    b = (2, 0)
    d = (Fraction(1, 4), Fraction(3, 2))
    cases = [
        ((2, 0), Fraction(1, 4)),
        ((1, 1), Fraction(23, 20)),
        ((0, 2), Fraction(13, 10)),
    ]
    for x, expected in cases:
        adjustment = sum(abs(v - w) for v, w in zip(x, b, strict=True)) // 2
        objective = sum(min(v, w) for v, w in zip(x, d, strict=True)) - Fraction(1, 10) * adjustment
        checks[f"equation_{x}"] = objective == expected and sum(x) == sum(b)

    result = {
        "schema": "flowcast-documentation-checks-v1",
        "markdown_files": len(files),
        "relative_links": links,
        "broken_links": bad,
        "checks": checks,
        "solver_calls": 0,
    }
    if output is not None:
        if output.exists():
            raise SystemExit(f"Use a fresh output destination: {output}")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    if not all(checks.values()):
        print(json.dumps(result, indent=2))
        raise SystemExit(1)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify FlowCast documentation links and math.")
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional fresh JSON path for saving check output.",
    )
    args = parser.parse_args()
    result = check_documentation(args.output)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

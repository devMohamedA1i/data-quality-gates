"""CLI for data-quality-gates."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

from . import __version__
from .core import run_gates


def build_parser():
    p = argparse.ArgumentParser(
        prog="data-quality-gates", description="Run declarative quality expectations over records."
    )
    p.add_argument("data", type=Path, help="JSONL or CSV data file (or - for stdin JSONL)")
    p.add_argument("--rules", type=Path, required=True, help="rules JSON: [{type, column, ...}]")
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--fail-on-failure", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def _load_data(path):
    text = sys.stdin.read() if str(path) == "-" else Path(path).read_text(encoding="utf-8")
    if str(path).endswith(".csv"):
        return list(csv.DictReader(text.splitlines()))
    return [json.loads(line) for line in text.splitlines() if line.strip()]


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        records = _load_data(args.data)
        rules = json.loads(args.rules.read_text(encoding="utf-8"))
        if isinstance(rules, dict):
            rules = rules.get("rules", [])
        report = run_gates(records, rules)
        if args.format == "json":
            print(json.dumps(report, indent=2))
        else:
            for result in report["results"]:
                mark = "PASS" if result["passed"] else "FAIL"
                print(
                    f"{mark} {result['type']}({result['column']}) "
                    f"failures={result['failures']}/{result['checked']}"
                )
        return 1 if args.fail_on_failure and not report["ok"] else 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

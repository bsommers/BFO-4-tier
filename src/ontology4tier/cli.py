"""`o4t check --at T`. Exit 0: checked and clean. 1: violations. 2: the check could not be made."""

import argparse
import sys
from datetime import datetime
from pathlib import Path

from ontology4tier.loader import load
from ontology4tier.rules import check

ROOT = Path(__file__).parents[2]


def parse_time(text: str) -> datetime:
    at = datetime.fromisoformat(text)
    if at.utcoffset() is None:
        raise ValueError(f"time needs a timezone, for example 2026-11-25T12:00:00Z: {text}")
    return at


def run_check(at: str, data: Path) -> int:
    when = parse_time(at)
    instances = sorted(data.glob("*.ttl"))
    if not instances:
        raise ValueError(f"no .ttl files in {data}")
    graph = load(sorted((ROOT / "ontology").glob("*.ttl")) + instances)
    findings = check(graph, when)
    names = graph.namespace_manager
    for finding in findings:
        print(f"{finding.rule} {finding.focus.n3(names)}: {finding.message}")
    if not findings:
        print("no findings")
    return 1 if findings else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="o4t", description="4-tier ontology demo")
    commands = parser.add_subparsers(dest="command", required=True)
    checking = commands.add_parser("check", help="check the rules at a time")
    checking.add_argument("--at", required=True, help="time with a timezone")
    checking.add_argument("--data", type=Path, default=ROOT / "data", help="instance directory")
    try:
        args = parser.parse_args(argv)
    except SystemExit as stop:  # argparse has already printed why
        return int(stop.code or 0)
    try:
        return run_check(args.at, args.data)
    # Anything unexpected must be 2: Python's own exit status for a traceback is 1.
    except Exception as error:  # noqa: BLE001
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

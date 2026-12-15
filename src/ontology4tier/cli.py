"""`o4t check`, `o4t apply`, `o4t export`. Exit 0: done, no violations. 1: violations. 2: failed."""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

from rdflib import Graph

from ontology4tier.events import RuleViolation, apply, read_event, to_turtle
from ontology4tier.export import dumps, to_scene
from ontology4tier.loader import load, load_parts
from ontology4tier.rules import Finding, check

ROOT = Path(__file__).parents[2]


def parse_time(text: str) -> datetime:
    at = datetime.fromisoformat(text)
    if at.utcoffset() is None:
        raise ValueError(f"time needs a timezone, for example 2026-11-25T12:00:00Z: {text}")
    return at


def model_files(data: Path) -> tuple[list[Path], list[Path]]:
    """The ontology files (tiers 1-3) and the instance files in `data`."""
    instances = sorted(data.glob("*.ttl"))
    if not instances:
        raise ValueError(f"no .ttl files in {data}")
    return sorted((ROOT / "ontology").glob("*.ttl")), instances


def load_model(data: Path) -> tuple[Graph, Graph]:
    """The four tiers as one graph, and the ontology (tiers 1-3) alone."""
    schema, instances = model_files(data)
    return load(schema + instances), load(schema)


def report(findings: list[Finding], graph: Graph) -> None:
    names = graph.namespace_manager
    for finding in findings:
        print(f"{finding.rule} {finding.focus.n3(names)}: {finding.message}")


def run_check(at: str, data: Path) -> int:
    when = parse_time(at)
    graph, _ = load_model(data)
    findings = check(graph, when)
    report(findings, graph)
    if not findings:
        print("no findings")
    return 1 if findings else 0


def run_apply(path: Path, data: Path, out: Path) -> int:
    """Write the instances after the event to OUT/state.ttl. The input files are not changed."""
    event = read_event(path)
    target = out / "state.ttl"
    others = [p.name for p in out.glob("*.ttl") if p.name != target.name]
    if others:
        raise ValueError(f"{out} holds other data ({others[0]}); choose another --out")
    graph, schema = load_model(data)
    try:
        new = apply(graph, event)
    except RuleViolation as refusal:
        report(refusal.findings, graph)
        return 1
    changed = set(new) != set(graph)
    instances = Graph()
    for prefix, namespace in new.namespaces():
        instances.bind(prefix, namespace)
    for triple in new:
        if triple not in schema:
            instances.add(triple)
    text = to_turtle(instances)
    out.mkdir(parents=True, exist_ok=True)
    partial = out / "state.ttl.tmp"
    partial.write_text(text, encoding="utf-8")
    os.replace(partial, target)
    what = "applied" if changed else "already applied"
    print(f"{what}: {event.type} {event.reservation} -> {target}")
    return 0


def run_export(out: Path, data: Path) -> int:
    """Write the model as a scene document for the visualizer. No rule is checked."""
    schema, instances = model_files(data)
    parts, _ = load_parts(schema + instances)
    doc = to_scene(parts[: len(schema)], parts[len(schema) :])
    text = dumps(doc)
    out.parent.mkdir(parents=True, exist_ok=True)
    partial = out.with_name(out.name + ".tmp")
    try:
        partial.write_text(text, encoding="utf-8", newline="\n")
        os.replace(partial, out)
    finally:
        partial.unlink(missing_ok=True)
    shown = out.resolve()
    if shown.is_relative_to(ROOT.resolve()):
        shown = shown.relative_to(ROOT.resolve())
    print(f"exported: {len(doc['nodes'])} nodes, {len(doc['edges'])} edges -> {shown}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="o4t", description="4-tier ontology demo")
    commands = parser.add_subparsers(dest="command", required=True)
    checking = commands.add_parser("check", help="check the rules at a time")
    checking.add_argument("--at", required=True, help="time with a timezone")
    checking.add_argument("--data", type=Path, default=ROOT / "data", help="instance directory")
    applying = commands.add_parser("apply", help="apply a check-in or check-out event")
    applying.add_argument("event", type=Path, help="event file (JSON)")
    applying.add_argument("--data", type=Path, default=ROOT / "data", help="instance directory")
    applying.add_argument(
        "--out", type=Path, default=ROOT / "output" / "state", help="where to write the result"
    )
    exporting = commands.add_parser("export", help="write the model for the graph visualizer")
    exporting.add_argument(
        "--out", type=Path, default=ROOT / "output" / "hotel-4tier.json", help="file to write"
    )
    exporting.add_argument("--data", type=Path, default=ROOT / "data", help="instance directory")
    try:
        args = parser.parse_args(argv)
    except SystemExit as stop:  # argparse has already printed why
        return int(stop.code or 0)
    try:
        if args.command == "apply":
            return run_apply(args.event, args.data, args.out)
        if args.command == "export":
            return run_export(args.out, args.data)
        return run_check(args.at, args.data)
    # Anything unexpected must be 2: Python's own exit status for a traceback is 1.
    except Exception as error:  # noqa: BLE001
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

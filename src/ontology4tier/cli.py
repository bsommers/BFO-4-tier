"""`o4t check`, `o4t who-can-open`, `o4t apply`, `o4t export`. Exit 0: done, no violations. 1: violations. 2: failed."""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

from rdflib import Graph, URIRef

from ontology4tier.access import who_can_open
from ontology4tier.events import NAME, RuleViolation, apply, read_event, to_turtle
from ontology4tier.export import dumps, to_scene
from ontology4tier.loader import load_parts
from ontology4tier.model import ROOT, load_model, model_files, resolve_data
from ontology4tier.rules import Finding, check

# Where `apply` leaves the state that later commands continue from. Read at call time.
STATE_DIR = ROOT / "output" / "state"
DATA_NS = "https://example.org/o4t/data#"


def parse_time(text: str) -> datetime:
    at = datetime.fromisoformat(text)
    if at.utcoffset() is None:
        raise ValueError(f"time needs a timezone, for example 2026-11-25T12:00:00Z: {text}")
    return at


def report(findings: list[Finding], graph: Graph) -> None:
    names = graph.namespace_manager
    for finding in findings:
        print(f"{finding.rule} {finding.focus.n3(names)}: {finding.message}")


def choose_data(data: Path | None, fresh: bool, overlay: Path | None, state_dir: Path) -> Path:
    """The instance directory, naming the state file on stderr when it is used."""
    directory, state = resolve_data(data, fresh, overlay, state_dir)
    if state is not None:
        shown = state.resolve()
        if shown.is_relative_to(ROOT.resolve()):
            shown = shown.relative_to(ROOT.resolve())
        print(f"using state file {shown} (--fresh to ignore it)", file=sys.stderr)
    return directory


def run_check(at: str, data: Path | None, fresh: bool = False, overlay: Path | None = None) -> int:
    when = parse_time(at)
    graph, _ = load_model(choose_data(data, fresh, overlay, STATE_DIR), overlay)
    findings = check(graph, when)
    report(findings, graph)
    if not findings:
        print("no findings")
    return 1 if findings else 0


def run_who_can_open(
    room: str, at: str, data: Path | None, fresh: bool = False, overlay: Path | None = None
) -> int:
    """Print who may open ROOM at a time, as `guest key lock`, or `no one`."""
    if not NAME.fullmatch(room):
        raise ValueError(f"not a room name: {room!r}")
    when = parse_time(at)
    graph, _ = load_model(choose_data(data, fresh, overlay, STATE_DIR), overlay)
    grants = who_can_open(graph, URIRef(DATA_NS + room), when)
    names = graph.namespace_manager
    for grant in grants:
        print(" ".join(term.n3(names) for term in grant))
    if not grants:
        print("no one")
    return 0


def run_apply(path: Path, data: Path | None, out: Path | None, fresh: bool = False) -> int:
    """Write the instances after the event to OUT/state.ttl. The input files are not changed."""
    event = read_event(path)
    out = STATE_DIR if out is None else out
    target = out / "state.ttl"
    others = [p.name for p in out.glob("*.ttl") if p.name != target.name]
    if others:
        raise ValueError(f"{out} holds other data ({others[0]}); choose another --out")
    graph, schema = load_model(choose_data(data, fresh, None, out))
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


def run_export(out: Path, data: Path | None = None, overlay: Path | None = None) -> int:
    """Write the model as a scene document for the visualizer. No rule is checked.

    Reads the seed data, never the state file, unless `data` is given.
    """
    schema, instances = model_files(ROOT / "data" if data is None else data, overlay)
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


OVERLAY_HELP = "directory with ontology/ and data/ files that replace or add to the model"


def add_model_options(command: argparse.ArgumentParser) -> None:
    """--data, --fresh and --overlay: which model files a command loads."""
    command.add_argument("--overlay", type=Path, default=None, help=OVERLAY_HELP)
    where = command.add_mutually_exclusive_group()
    where.add_argument("--data", type=Path, default=None, help="instance directory")
    where.add_argument("--fresh", action="store_true", help="ignore the state of earlier runs")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="o4t", description="4-tier ontology demo")
    commands = parser.add_subparsers(dest="command", required=True)
    checking = commands.add_parser("check", help="check the rules at a time")
    checking.add_argument("--at", required=True, help="time with a timezone")
    add_model_options(checking)
    asking = commands.add_parser("who-can-open", help="who may open a room at a time")
    asking.add_argument("room", help="room name, for example Room_204")
    asking.add_argument("--at", required=True, help="time with a timezone")
    add_model_options(asking)
    applying = commands.add_parser("apply", help="apply a check-in or check-out event")
    applying.add_argument("event", type=Path, help="event file (JSON)")
    start = applying.add_mutually_exclusive_group()
    start.add_argument("--data", type=Path, default=None, help="instance directory")
    start.add_argument("--fresh", action="store_true", help="start from the seed data")
    applying.add_argument(
        "--out", type=Path, default=None, help="where to write the result (default output/state)"
    )
    exporting = commands.add_parser("export", help="write the model for the graph visualizer")
    exporting.add_argument(
        "--out", type=Path, default=ROOT / "output" / "hotel-4tier.json", help="file to write"
    )
    exporting.add_argument("--data", type=Path, default=None, help="instance directory")
    exporting.add_argument("--overlay", type=Path, default=None, help=OVERLAY_HELP)
    try:
        args = parser.parse_args(argv)
    except SystemExit as stop:  # argparse has already printed why
        return int(stop.code or 0)
    try:
        if args.command == "apply":
            return run_apply(args.event, args.data, args.out, args.fresh)
        if args.command == "export":
            return run_export(args.out, args.data, args.overlay)
        if args.command == "who-can-open":
            return run_who_can_open(args.room, args.at, args.data, args.fresh, args.overlay)
        return run_check(args.at, args.data, args.fresh, args.overlay)
    # Anything unexpected must be 2: Python's own exit status for a traceback is 1.
    except Exception as error:  # noqa: BLE001
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

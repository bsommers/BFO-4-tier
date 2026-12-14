"""T11: quotes, Turtle and SPARQL syntax in events and names are literal text or rejected."""

from pathlib import Path

import pytest
from rdflib import RDFS, Graph, Literal, Namespace

from ontology4tier.events import apply, parse_event, read_event, to_turtle
from ontology4tier.loader import load

ROOT = Path(__file__).parents[2]
PATHS = sorted((ROOT / "ontology").glob("*.ttl")) + sorted((ROOT / "data").glob("*.ttl"))
DATA = Namespace("https://example.org/o4t/data#")
EVENT = {
    "type": "check_in",
    "reservation": "res_8850",
    "guest": "guest_sam_rivera",
    "room": "205",
    "at": "2026-11-25T15:30:00Z",
}
HOSTILE = [
    'Sam "the" Rivera',
    'ends with a quote"',
    '""" . data:Room_206 hosp:status "Available" . """',
    "back\\slash\\",
    "line\nbreak\r\n\ttab",
    "} ; DROP ALL ; #",
    "<https://example.org/o4t/data#Room_206>",
]


@pytest.mark.parametrize("name", HOSTILE)
def test_a_hostile_name_stays_a_literal(name):
    graph = load(PATHS)
    graph.set((DATA.guest_sam_rivera, RDFS.label, Literal(name)))
    after = apply(graph, parse_event(EVENT))
    written = Graph().parse(data=to_turtle(after), format="turtle")
    assert set(written) == set(after)
    assert written.value(DATA.guest_sam_rivera, RDFS.label) == Literal(name)


@pytest.mark.parametrize("field", ["type", "reservation", "guest", "room", "at"])
@pytest.mark.parametrize("value", [*HOSTILE, "res_8841> ?s ?p <x", "", None, 7, ["x"]])
def test_hostile_event_values_are_rejected(field, value):
    with pytest.raises(ValueError):
        apply(load(PATHS), parse_event(EVENT | {field: value}))


@pytest.mark.parametrize(
    "event",
    [[], "check_in", {}, EVENT | {"extra": 1}, {k: v for k, v in EVENT.items() if k != "guest"}],
    ids=["list", "string", "empty", "extra-key", "missing-key"],
)
def test_wrong_shape_is_rejected(event):
    with pytest.raises(ValueError):
        parse_event(event)


@pytest.mark.parametrize(
    "text",
    ["{", '{"type": "check_out", "type": "check_in"}', "[" * 100_000, " " * 70_000],
    ids=["truncated", "duplicate-key", "deep", "huge"],
)
def test_bad_files_are_rejected(tmp_path, text):
    path = tmp_path / "event.json"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(ValueError):
        read_event(path)

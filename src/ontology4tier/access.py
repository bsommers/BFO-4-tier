"""Who may open a room, according to the facts in the graph."""

from datetime import datetime
from pathlib import Path
from typing import NamedTuple

from rdflib import RDF, XSD, Graph, Literal, URIRef

QUERY = Path(__file__).parents[2] / "queries" / "who_can_open.rq"
ROOM = URIRef("https://example.org/o4t/hosp#Room")


class Grant(NamedTuple):
    guest: URIRef
    key: URIRef
    lock: URIRef


def who_can_open(graph: Graph, room: URIRef, at: datetime) -> list[Grant]:
    """Entitlements at `at`. A key still marked active without one is rule R2's business."""
    if at.utcoffset() is None:
        raise ValueError("time needs a timezone")
    if (room, RDF.type, ROOM) not in graph:
        raise ValueError(f"unknown room {room}")
    bindings = {"room": room, "at": Literal(at.isoformat(), datatype=XSD.dateTime)}
    rows = graph.query(QUERY.read_text(encoding="utf-8"), initBindings=bindings)
    return [Grant(*row) for row in rows]

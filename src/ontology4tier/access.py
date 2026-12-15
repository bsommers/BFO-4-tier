"""Who may open a room, according to the facts in the graph."""

from datetime import datetime
from pathlib import Path
from typing import NamedTuple

from rdflib import RDF, XSD, Graph, Literal, URIRef

from ontology4tier.identity import canonical, merge_guests

QUERY = Path(__file__).parents[2] / "queries" / "who_can_open.rq"
ROOM = URIRef("https://example.org/o4t/hosp#Room")
ISSUED_TO = URIRef("https://example.org/o4t/iot#issuedTo")


class Grant(NamedTuple):
    guest: URIRef
    key: URIRef
    lock: URIRef


def who_can_open(graph: Graph, room: URIRef, at: datetime) -> list[Grant]:
    """Entitlements at `at`. A key still marked active without one is rule R2's business.

    Guest records that share a loyalty number are one guest, as in `check`. Each grant names
    the record the key was issued to.
    """
    if at.utcoffset() is None:
        raise ValueError("time needs a timezone")
    if (room, RDF.type, ROOM) not in graph:
        raise ValueError(f"unknown room {room}")
    bindings = {"room": room, "at": Literal(at.isoformat(), datatype=XSD.dateTime)}
    rows = merge_guests(graph).query(QUERY.read_text(encoding="utf-8"), initBindings=bindings)
    root = canonical(graph)
    grants = {
        Grant(holder, key, lock)
        for merged, key, lock in rows
        for holder in graph.objects(key, ISSUED_TO)
        if root(holder) == merged
    }
    return sorted(grants)

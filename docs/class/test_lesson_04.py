"""Lesson 4: three records of one guest are one guest, and who may open a room follows."""

from datetime import UTC, datetime
from pathlib import Path

from rdflib import RDF, Graph, Namespace

from ontology4tier.access import Grant, who_can_open
from ontology4tier.identity import canonical, merge_guests
from ontology4tier.loader import LoadError
from ontology4tier.model import load_model
from ontology4tier.rules import check

AT = datetime(2026, 11, 25, 12, 0, tzinfo=UTC)
MID = Namespace("https://example.org/o4t/mid#")
HOSP = Namespace("https://example.org/o4t/hosp#")
IOT = Namespace("https://example.org/o4t/iot#")
DATA = Namespace("https://example.org/o4t/data#")
# The key and the record it was issued to are what the exercise leaves alone.
DIFFERS_ABOUT = ["https://example.org/o4t/data#MobileKey_441"]
RECORDS = [
    DATA.guest_jane_doe,
    DATA.guest_booking_j_doe,
    DATA.guest_spa_jane,
    DATA.guest_namesake,
    DATA.guest_sam_rivera,
]


def load_work(work: Path) -> Graph:
    try:
        graph, _ = load_model(overlay=work)
    except (LoadError, ValueError) as problem:
        raise AssertionError(f"your files do not load: {problem}") from None
    return graph


def test_exercise(work: Path) -> None:
    graph = load_work(work)

    # The facts the exercise must not change: the stay is Jane Doe's and the key went to the spa record.
    assert (DATA.MobileKey_441, IOT.issuedTo, DATA.guest_spa_jane) in graph, (
        "the key must stay issued to data:guest_spa_jane; merge the records instead"
    )
    assert (DATA.res_8841, HOSP.forGuest, DATA.guest_jane_doe) in graph, (
        "the reservation must stay with data:guest_jane_doe; merge the records instead"
    )
    for record in RECORDS:
        assert (record, RDF.type, MID.Person) in graph, f"{record} is gone or is not a mid:Person"

    # The merge itself, taken on the graph as written: the three records of Jane share a record.
    root = canonical(graph)
    assert root(DATA.guest_spa_jane) == root(DATA.guest_jane_doe), (
        "data:guest_spa_jane and data:guest_jane_doe are still two guests"
    )
    assert root(DATA.guest_booking_j_doe) == root(DATA.guest_jane_doe), (
        "data:guest_booking_j_doe and data:guest_jane_doe are no longer one guest"
    )
    merged = canonical(merge_guests(graph))
    for other in (DATA.guest_namesake, DATA.guest_sam_rivera):
        assert root(other) != root(DATA.guest_jane_doe), f"{other} was merged into Jane Doe"
        assert merged(other) != merged(DATA.guest_jane_doe), f"{other} was merged into Jane Doe"
    assert root(DATA.guest_namesake) != root(DATA.guest_sam_rivera), "two other people were merged"

    grants = who_can_open(graph, DATA.Room_204, AT)
    assert grants == [Grant(DATA.guest_spa_jane, DATA.MobileKey_441, DATA.Door_Lock_204)], (
        f"who can open Room 204 is {[tuple(map(str, g)) for g in grants]}"
    )

    findings = check(graph, AT)
    assert not findings, f"the rules report: {[f.rule for f in findings]}"

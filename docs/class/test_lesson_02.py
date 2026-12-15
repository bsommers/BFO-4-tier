"""Lesson 2: a guest is a role a person bears, not a kind of person."""

from datetime import UTC, datetime
from pathlib import Path

from rdflib import RDF, RDFS, Graph, Namespace, URIRef

from ontology4tier.loader import LoadError
from ontology4tier.model import load_model
from ontology4tier.rules import check

AT = datetime(2026, 11, 25, 12, 0, tzinfo=UTC)
MID = Namespace("https://example.org/o4t/mid#")
HOSP = Namespace("https://example.org/o4t/hosp#")
DATA = Namespace("https://example.org/o4t/data#")
ROLE = URIRef("http://purl.obolibrary.org/obo/BFO_0000023")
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
    kinds_of_person = sorted(str(c) for c in graph.subjects(RDFS.subClassOf, MID.Person))
    assert not kinds_of_person, f"a class is still a kind of person: {kinds_of_person}"

    for record in RECORDS:
        assert (record, RDF.type, MID.Person) in graph, f"{record} is not typed mid:Person"

    jane = DATA.guest_jane_doe
    roles = [r for r in graph.objects(jane, MID.bearerOf) if (r, RDF.type, HOSP.GuestRole) in graph]
    assert roles, "Jane Doe does not bear a role of type hosp:GuestRole"
    assert ROLE in set(graph.transitive_objects(HOSP.GuestRole, RDFS.subClassOf)), (
        "hosp:GuestRole no longer climbs to BFO role"
    )

    findings = check(graph, AT)
    assert not findings, f"the rules report: {[f.rule for f in findings]}"

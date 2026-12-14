"""T09: guest records merge on a shared loyalty number, never on a name."""

from pathlib import Path

from rdflib import RDF, RDFS, Literal, Namespace

from ontology4tier.identity import merge_guests
from ontology4tier.loader import load

ROOT = Path(__file__).parents[2]
PATHS = sorted((ROOT / "ontology").glob("*.ttl")) + sorted((ROOT / "data").glob("*.ttl"))
DATA = Namespace("https://example.org/o4t/data#")
HOSP = Namespace("https://example.org/o4t/hosp#")
MID = Namespace("https://example.org/o4t/mid#")
RECORDS = [DATA.guest_jane_doe, DATA.guest_booking_j_doe, DATA.guest_spa_jane]


def people(graph):
    return set(graph.subjects(RDF.type, MID.Person))


def test_three_records_become_one_and_the_namesake_stays():
    graph = load(PATHS)
    assert people(graph) == {*RECORDS, DATA.guest_namesake, DATA.guest_sam_rivera}
    merged = merge_guests(graph)
    survivor = min(RECORDS, key=str)
    assert people(merged) == {survivor, DATA.guest_namesake, DATA.guest_sam_rivera}
    assert (DATA.res_8841, HOSP.forGuest, survivor) in merged
    gone = set(RECORDS) - {survivor}
    assert not [t for t in merged if gone & set(t)]
    assert people(graph) == {*RECORDS, DATA.guest_namesake, DATA.guest_sam_rivera}  # input untouched


def test_same_name_without_a_number_stays_apart():
    graph = load(PATHS)
    for person in (DATA.a, DATA.b, DATA.c):
        graph.add((person, RDF.type, MID.Person))
        graph.add((person, RDFS.label, Literal("Sam Roe")))
    graph.add((DATA.b, HOSP.loyaltyNumber, Literal("  ")))
    graph.add((DATA.c, HOSP.loyaltyNumber, Literal("  ")))
    assert {DATA.a, DATA.b, DATA.c} <= people(merge_guests(graph))

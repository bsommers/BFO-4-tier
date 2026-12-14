"""T01 and T02: every class climbs to BFO, and no file looks upward."""

from pathlib import Path

from rdflib import OWL, RDF, RDFS, Graph, URIRef

from ontology4tier.loader import load

ROOT = Path(__file__).parents[2]
FILES = {
    "tier1-bfo.ttl": 1,
    "tier2-middle.ttl": 2,
    "tier3-hospitality.ttl": 3,
    "tier3-iot-security.ttl": 3,
    "tier3-vocabulary.ttl": 3,
    "hotel-ops.ttl": 4,
    "smart-building.ttl": 4,
    "security-network.ttl": 4,
}
PATHS = [ROOT / ("data" if tier == 4 else "ontology") / name for name, tier in FILES.items()]
BFO = "http://purl.obolibrary.org/obo/BFO_"
CONTINUANT, OCCURRENT = URIRef(BFO + "0000002"), URIRef(BFO + "0000003")


def classes(graph):
    return set(graph.subjects(RDF.type, OWL.Class))


def ancestors(graph, cls):
    return set(graph.transitive_objects(cls, RDFS.subClassOf))


def upward_references(tiered_graphs):
    """(tier, term) for every use of a term first described by a higher tier."""
    home = {}
    for tier, graph in sorted(tiered_graphs, key=lambda pair: pair[0]):
        for subject in graph.subjects():
            home.setdefault(subject, tier)
    return [
        (tier, term)
        for tier, graph in tiered_graphs
        for s, p, o in graph
        if p != OWL.imports
        for term in (s, p, o)
        if home.get(term, 0) > tier
    ]


def test_every_class_reaches_bfo():
    graph = load(PATHS)
    stranded = [
        c for c in classes(graph) if not any(str(a).startswith(BFO) for a in ancestors(graph, c))
    ]
    assert classes(graph) and not stranded


def test_every_instance_reaches_bfo():
    graph = load(PATHS)
    schema = {OWL.Ontology, OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty}
    instances = [s for s in set(graph.subjects()) if not schema & set(graph.objects(s, RDF.type))]
    stranded = [
        i
        for i in instances
        if not any(
            str(a).startswith(BFO)
            for cls in graph.objects(i, RDF.type)
            for a in ancestors(graph, cls)
        )
    ]
    assert instances and not stranded


def test_nothing_is_both_continuant_and_occurrent():
    graph = load(PATHS)
    both = [c for c in classes(graph) if {CONTINUANT, OCCURRENT} <= ancestors(graph, c)]
    assert not both


def test_no_file_refers_to_a_higher_tier():
    tiered = [(FILES[p.name], Graph().parse(p, format="turtle")) for p in PATHS]
    assert upward_references(tiered) == []


def test_upward_reference_is_detected():
    low, high = Graph(), Graph()
    a, b = URIRef("urn:x:a"), URIRef("urn:x:b")
    low.add((a, RDFS.subClassOf, b))
    high.add((b, RDF.type, OWL.Class))
    assert upward_references([(2, low), (3, high)]) == [(2, b)]

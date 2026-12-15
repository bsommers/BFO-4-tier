"""Lesson 3: a VLAN is information, and a term in another organisation's namespace is not yours."""

from datetime import UTC, datetime
from pathlib import Path

from rdflib import OWL, RDF, RDFS, Graph, Namespace, URIRef

from ontology4tier.loader import LoadError
from ontology4tier.model import load_model
from ontology4tier.rules import check

AT = datetime(2026, 11, 25, 12, 0, tzinfo=UTC)
MID = Namespace("https://example.org/o4t/mid#")
IOT = Namespace("https://example.org/o4t/iot#")
INFORMATION = URIRef("http://purl.obolibrary.org/obo/BFO_0000031")
MATERIAL = URIRef("http://purl.obolibrary.org/obo/BFO_0000040")
# Someone else's namespaces: the current Common Core Ontologies IRI base and the older one.
NOT_OURS = (
    "https://www.commoncoreontologies.org/",
    "http://www.ontologyrepository.com/CommonCoreOntologies/",
)
VLANS = [IOT.VLAN, IOT.GuestVLAN, IOT.RestrictedVLAN]
DEVICES = [IOT.SmartLock, IOT.HVACController, IOT.LightingSystem]


def load_work(work: Path) -> Graph:
    try:
        graph, _ = load_model(overlay=work)
    except (LoadError, ValueError) as problem:
        raise AssertionError(f"your files do not load: {problem}") from None
    return graph


def test_exercise(work: Path) -> None:
    graph = load_work(work)

    minted = sorted(str(s) for s in set(graph.subjects()) if str(s).startswith(NOT_OURS))
    assert not minted, f"a term is minted in someone else's namespace: {minted}"

    for vlan in VLANS:
        above = set(graph.transitive_objects(vlan, RDFS.subClassOf))
        assert (vlan, RDF.type, OWL.Class) in graph, f"{vlan} is no longer a class"
        assert INFORMATION in above, (
            f"{vlan} does not reach BFO information (a generically dependent continuant)"
        )
        assert MATERIAL not in above, (
            f"{vlan} still reaches BFO material entity: a VLAN is not hardware"
        )

    for device in DEVICES:
        assert (device, RDF.type, OWL.Class) in graph, f"{device} is no longer a class"
        above = set(graph.transitive_objects(device, RDFS.subClassOf))
        assert MID.IoTDevice in above, f"{device} does not reach mid:IoTDevice"

    findings = check(graph, AT)
    assert not findings, f"the rules report: {[f.rule for f in findings]}"

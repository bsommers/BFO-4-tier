"""Check the facts against rules R1-R4 (`shapes/hotel.shacl.ttl`)."""

from datetime import datetime
from pathlib import Path
from typing import NamedTuple

from pyshacl import validate
from rdflib import RDF, XSD, Graph, Literal, Namespace, URIRef
from rdflib.plugins.sparql import prepareQuery

from ontology4tier.identity import merge_guests
from ontology4tier.loader import literal_problem

SHAPES = Path(__file__).parents[2] / "shapes" / "hotel.shacl.ttl"
SH = Namespace("http://www.w3.org/ns/shacl#")
ROOM = URIRef("https://example.org/o4t/hosp#Room")
# The time being checked reaches the SPARQL constraints as this one triple.
CLOCK = URIRef("urn:o4t:check")
CLOCK_TIME = URIRef("urn:o4t:at")


class Finding(NamedTuple):
    rule: str
    focus: URIRef
    message: str


class _PreparedGraph(Graph):
    """A data graph that parses each rule query once; pyshacl asks again for every focus node."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._prepared = {}

    def query(
        self,
        query_object,
        processor="sparql",
        result="sparql",
        initNs=None,
        initBindings=None,
        use_store_provided=True,
        **kwargs,
    ):
        if isinstance(query_object, str):
            text = query_object
            query_object = self._prepared.get(text)
            if query_object is None:
                query_object = prepareQuery(text, initNs=initNs or dict(self.namespaces()))
                self._prepared[text] = query_object
        return super().query(
            query_object, processor, result, initNs, initBindings, use_store_provided, **kwargs
        )


def check(graph: Graph, at: datetime) -> list[Finding]:
    """Every rule violation at `at`, sorted. Raises ValueError if the check cannot be made."""
    if at.utcoffset() is None:
        raise ValueError("time needs a timezone")
    for term in graph.objects():
        if reason := literal_problem(term):
            raise ValueError(f"{reason}: {term}")
    if not any(graph.subjects(RDF.type, ROOM)):
        raise ValueError("nothing to check: the data has no rooms")

    merged = merge_guests(graph)
    facts = _PreparedGraph(merged.store, merged.identifier)  # same triples, no copy
    facts.remove((None, CLOCK_TIME, None))
    facts.add((CLOCK, CLOCK_TIME, Literal(at.isoformat(), datatype=XSD.dateTime)))

    shapes = Graph().parse(SHAPES, format="turtle")
    conforms, report, _ = validate(facts, shacl_graph=shapes, inference="none")
    if not isinstance(report, Graph):  # pyshacl returns a failure object instead of raising
        raise RuntimeError(f"rules did not run: {report}")  # noqa: TRY004

    findings = set()
    for result in report.objects(predicate=SH.result):
        shape = report.value(result, SH.sourceShape)
        # Shapes are named rules:R<n>-<what>.
        rule = str(shape).rpartition("#")[2].partition("-")[0]
        focus = report.value(result, SH.focusNode)
        message = report.value(result, SH.resultMessage)
        findings.add(Finding(rule, focus, str(message)))
    if bool(findings) == conforms:
        raise RuntimeError("rules did not run: report and findings disagree")
    return sorted(findings)

"""SKOS tags: broader tags find narrower ones, and no rule depends on a tag."""

from datetime import datetime
from pathlib import Path

from rdflib import RDF, SKOS, Graph, Literal, Namespace

from ontology4tier.loader import load
from ontology4tier.rules import check

ROOT = Path(__file__).parents[2]
PATHS = sorted((ROOT / "ontology").glob("*.ttl")) + sorted((ROOT / "data").glob("*.ttl"))
DATA = Namespace("https://example.org/o4t/data#")
MID = Namespace("https://example.org/o4t/mid#")
VOC = Namespace("https://example.org/o4t/vocab#")


def tagged(graph, tag):
    query = (ROOT / "queries" / "tagged.rq").read_text(encoding="utf-8")
    return {row.thing for row in graph.query(query, initBindings={"tag": tag})}


def test_a_broad_tag_finds_what_narrower_tags_mark():
    graph = load(PATHS)
    assert tagged(graph, VOC.PaymentData) == {DATA.PaymentToken_8841, DATA.POS_VLAN}
    assert tagged(graph, VOC.IdentityData) == {DATA.IDScan_8841}
    assert tagged(graph, VOC.SensitiveData) == {
        DATA.PaymentToken_8841,
        DATA.POS_VLAN,
        DATA.IDScan_8841,
    }


def test_every_tag_is_in_the_scheme_with_one_preferred_label():
    graph = load(PATHS)
    tags = set(graph.subjects(RDF.type, MID.CategoryTag))
    assert tags == set(graph.objects(None, MID.taggedWith)) | {VOC.SensitiveData}
    for tag in tags:
        assert (tag, RDF.type, SKOS.Concept) in graph
        assert (tag, SKOS.inScheme, VOC.DataSensitivity) in graph
        assert len(list(graph.objects(tag, SKOS.prefLabel))) == 1


def test_another_spelling_names_the_same_tag():
    graph = load(PATHS)
    assert set(graph.subjects(SKOS.altLabel, Literal("card data", lang="en"))) == {VOC.PaymentData}


def test_rules_do_not_read_tags():
    graph = load(PATHS)
    bare = Graph()
    bare += graph
    bare.remove((None, MID.taggedWith, None))
    for at in ("2026-11-25T12:00:00Z", "2026-11-28T00:00:00Z"):
        when = datetime.fromisoformat(at)
        assert check(bare, when) == check(graph, when)

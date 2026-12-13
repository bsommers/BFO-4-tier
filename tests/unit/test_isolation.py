"""T08: an indirect route from a guest VLAN to a restricted VLAN is an R3 finding."""

from datetime import datetime
from pathlib import Path

from rdflib import RDF, Namespace

from ontology4tier.loader import load
from ontology4tier.rules import check

ROOT = Path(__file__).parents[2]
PATHS = sorted((ROOT / "ontology").glob("*.ttl")) + sorted((ROOT / "data").glob("*.ttl"))
DATA = Namespace("https://example.org/o4t/data#")
IOT = Namespace("https://example.org/o4t/iot#")
AT = datetime.fromisoformat("2026-11-25T12:00:00Z")


def test_indirect_route_to_the_pos_vlan():
    graph = load(PATHS)
    # guest -> printer -> POS, while the isolation claim is still asserted
    graph.add((DATA.Printer_VLAN, RDF.type, IOT.RestrictedVLAN))
    graph.add((DATA.Guest_VLAN_204, IOT.isolatedFrom, DATA.Printer_VLAN))
    graph.add((DATA.Staff_VLAN, RDF.type, IOT.RestrictedVLAN))
    graph.add((DATA.Guest_VLAN_204, IOT.isolatedFrom, DATA.Staff_VLAN))
    assert check(graph, AT) == []
    graph.add((DATA.Guest_VLAN_204, IOT.routesTo, DATA.hop))
    graph.add((DATA.hop, IOT.routesTo, DATA.POS_VLAN))
    findings = check(graph, AT)
    routes = [f for f in findings if f.focus == DATA.Guest_VLAN_204]
    assert [f.rule for f in routes] == ["R3"]
    assert str(DATA.POS_VLAN) in routes[0].message
    # The hop is not a declared VLAN, which is reported too.
    assert {f.rule for f in findings} == {"R3"}

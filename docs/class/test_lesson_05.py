"""Lesson 5: a claim of isolation is not a checked fact until nothing routes across it."""

from datetime import UTC, datetime
from pathlib import Path

from rdflib import RDF, Graph, Namespace

from ontology4tier.loader import LoadError
from ontology4tier.model import load_model
from ontology4tier.rules import check

AT = datetime(2026, 11, 25, 12, 0, tzinfo=UTC)
IOT = Namespace("https://example.org/o4t/iot#")
DATA = Namespace("https://example.org/o4t/data#")
# The lobby VLAN is the term this exercise adds to the main data.
DIFFERS_ABOUT = ["https://example.org/o4t/data#Lobby_VLAN"]
GUEST = [DATA.Guest_VLAN_204, DATA.Lobby_VLAN]
RESTRICTED = [DATA.POS_VLAN, DATA.BackOffice_VLAN]


def load_work(work: Path) -> Graph:
    try:
        graph, _ = load_model(overlay=work)
    except (LoadError, ValueError) as problem:
        raise AssertionError(f"your files do not load: {problem}") from None
    return graph


def test_exercise(work: Path) -> None:
    graph = load_work(work)

    for vlan in GUEST:
        assert (vlan, RDF.type, IOT.GuestVLAN) in graph, (
            f"{vlan} is gone or is not an iot:GuestVLAN"
        )
    for vlan in RESTRICTED:
        assert (vlan, RDF.type, IOT.RestrictedVLAN) in graph, (
            f"{vlan} is gone or is not an iot:RestrictedVLAN"
        )
    for vlan in GUEST:
        for other in RESTRICTED:
            assert (vlan, IOT.isolatedFrom, other) in graph, (
                f"the claim that {vlan} is isolated from {other} was removed"
            )

    findings = check(graph, AT)
    assert not findings, f"the rules report: {[f'{f.rule} {f.focus}' for f in findings]}"

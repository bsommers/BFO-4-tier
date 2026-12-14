"""T06: a refused event raises RuleViolation and leaves the graph as it was."""

from pathlib import Path

import pytest
from rdflib import Literal, Namespace

from ontology4tier.events import RuleViolation, apply, parse_event
from ontology4tier.loader import load

ROOT = Path(__file__).parents[2]
PATHS = sorted((ROOT / "ontology").glob("*.ttl")) + sorted((ROOT / "data").glob("*.ttl"))
DATA = Namespace("https://example.org/o4t/data#")
HOSP = Namespace("https://example.org/o4t/hosp#")
IOT = Namespace("https://example.org/o4t/iot#")


@pytest.fixture
def graph():
    return load(PATHS)


def check_in(**changes):
    event = {
        "type": "check_in",
        "reservation": "res_8850",
        "guest": "guest_sam_rivera",
        "room": "205",
        "at": "2026-11-25T15:30:00Z",
    }
    return parse_event(event | changes)


def refused(graph, event):
    before = set(graph)
    with pytest.raises(RuleViolation) as raised:
        apply(graph, event)
    assert set(graph) == before
    return [(f.rule, f.focus) for f in raised.value.findings]


def test_check_in_on_an_out_of_order_room_is_refused(graph):
    event = check_in(reservation="res_8860", guest="guest_namesake", room="206")
    assert ("R1", DATA.Room_206) in refused(graph, event)


@pytest.mark.parametrize("status", ["Occupied", "Dirty"])
def test_check_in_needs_an_available_room(graph, status):
    graph.set((DATA.Room_205, HOSP.status, Literal(status)))
    assert ("R1", DATA.Room_205) in refused(graph, check_in())


@pytest.mark.parametrize("at", ["2026-11-25T14:59:59Z", "2026-11-28T11:00:00Z"])
def test_check_in_outside_the_reservation_is_refused(graph, at):
    assert "R2" in {rule for rule, _ in refused(graph, check_in(at=at))}


def test_check_in_by_someone_else_is_refused(graph):
    assert "R2" in {r for r, _ in refused(graph, check_in(guest="guest_namesake"))}


def test_check_in_to_a_room_without_a_lock_is_refused(graph):
    graph.remove((DATA.Door_Lock_205, None, None))
    assert "R2" in {r for r, _ in refused(graph, check_in())}


def test_check_in_does_not_repair_a_broken_vlan(graph):
    graph.add((DATA.Guest_VLAN_205, IOT.routesTo, DATA.POS_VLAN))
    assert "R3" in {r for r, _ in refused(graph, check_in())}


def test_check_out_before_check_in_is_refused(graph):
    event = parse_event(
        {"type": "check_out", "reservation": "res_8850", "at": "2026-11-25T16:00:00Z"}
    )
    assert "R2" in {r for r, _ in refused(graph, event)}

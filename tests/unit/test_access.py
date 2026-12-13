"""T05: a key opens its room during [check-in, check-out) and [startsAt, endsAt)."""

from datetime import datetime, timedelta
from pathlib import Path

import pytest
import rdflib
from rdflib import RDF, Literal, Namespace

from ontology4tier.access import Grant, who_can_open
from ontology4tier.loader import load

ROOT = Path(__file__).parents[2]
PATHS = sorted((ROOT / "ontology").glob("*.ttl")) + sorted((ROOT / "data").glob("*.ttl"))
DATA = Namespace("https://example.org/o4t/data#")
HOSP = Namespace("https://example.org/o4t/hosp#")
IOT = Namespace("https://example.org/o4t/iot#")
MID = Namespace("https://example.org/o4t/mid#")
JANE = Grant(DATA.guest_jane_doe, DATA.MobileKey_441, DATA.Door_Lock_204)
CHECK_IN = datetime.fromisoformat("2026-11-24T15:15:00Z")
CHECK_OUT = datetime.fromisoformat("2026-11-26T09:30:00Z")
ENDS_AT = datetime.fromisoformat("2026-11-27T11:00:00Z")
SECOND = timedelta(seconds=1)


@pytest.fixture
def graph():
    return load(PATHS)


def check_out(graph, when=CHECK_OUT):
    event = DATA.CheckOut_8841
    graph.add((event, RDF.type, HOSP.CheckOutEvent))
    graph.add((event, HOSP.settlesReservation, DATA.res_8841))
    if when is not None:
        graph.add((event, MID.occurredAt, Literal(when.isoformat(), datatype=rdflib.XSD.dateTime)))


@pytest.mark.parametrize(
    "at, expected",
    [(CHECK_IN - SECOND, []), (CHECK_IN, [JANE]), (ENDS_AT - SECOND, [JANE]), (ENDS_AT, [])],
    ids=["before-check-in", "at-check-in", "before-end", "at-end"],
)
def test_half_open_stay(graph, at, expected):
    assert who_can_open(graph, DATA.Room_204, at) == expected


@pytest.mark.parametrize(
    "at, expected", [(CHECK_OUT - SECOND, [JANE]), (CHECK_OUT, [])], ids=["before", "at"]
)
def test_half_open_check_out(graph, at, expected):
    check_out(graph)
    assert who_can_open(graph, DATA.Room_204, at) == expected


def test_reservation_start_bounds_an_early_check_in(graph):
    graph.set(
        (DATA.CheckIn_8841, MID.occurredAt, Literal("2026-11-24T14:00:00Z", datatype=rdflib.XSD.dateTime))
    )
    start = datetime.fromisoformat("2026-11-24T15:00:00Z")
    assert who_can_open(graph, DATA.Room_204, start - SECOND) == []
    assert who_can_open(graph, DATA.Room_204, start) == [JANE]


def test_check_out_without_a_time_denies(graph):
    check_out(graph, when=None)
    assert who_can_open(graph, DATA.Room_204, CHECK_IN) == []


@pytest.mark.parametrize(
    "triple",
    [
        (DATA.MobileKey_441, IOT.isActive, Literal(False)),
        (DATA.MobileKey_441, IOT.issuedTo, DATA.guest_namesake),
        (DATA.Door_Lock_204, IOT.installedOnRoom, DATA.Room_205),
    ],
    ids=["inactive", "other-guest", "lock-moved"],
)
def test_broken_link_denies(graph, triple):
    graph.set(triple)
    assert who_can_open(graph, DATA.Room_204, CHECK_IN) == []


def test_other_room_is_closed(graph):
    assert who_can_open(graph, DATA.Room_205, CHECK_IN) == []


def test_naive_time_is_refused(graph):
    with pytest.raises(ValueError):
        who_can_open(graph, DATA.Room_204, CHECK_IN.replace(tzinfo=None))


def test_unknown_room_is_refused(graph):
    with pytest.raises(ValueError):
        who_can_open(graph, DATA.Room_999, CHECK_IN)

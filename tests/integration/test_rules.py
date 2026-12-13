"""T03 and T04: the seed data passes during the stay; each broken fixture gives its finding."""

from datetime import datetime
from pathlib import Path

import pytest
from rdflib import RDF, XSD, Literal, Namespace

from ontology4tier.loader import load
from ontology4tier.rules import check

ROOT = Path(__file__).parents[2]
PATHS = sorted((ROOT / "ontology").glob("*.ttl")) + sorted((ROOT / "data").glob("*.ttl"))
DATA = Namespace("https://example.org/o4t/data#")
HOSP = Namespace("https://example.org/o4t/hosp#")
IOT = Namespace("https://example.org/o4t/iot#")
MID = Namespace("https://example.org/o4t/mid#")
DURING = datetime.fromisoformat("2026-11-25T12:00:00Z")


@pytest.fixture
def graph():
    return load(PATHS)


def when(text):
    return Literal(text, datatype=XSD.dateTime)


def found(graph, at=DURING):
    return [(f.rule, f.focus) for f in check(graph, at)]


def check_out(graph, time="2026-11-25T09:30:00Z"):
    event = DATA.CheckOut_8841
    graph.add((event, RDF.type, HOSP.CheckOutEvent))
    graph.add((event, HOSP.settlesReservation, DATA.res_8841))
    if time is not None:
        graph.add((event, MID.occurredAt, when(time)))


def purge(graph):
    for item in (DATA.PaymentToken_8841, DATA.IDScan_8841):
        graph.remove((item, None, None))


def test_seed_data_is_clean_during_the_stay(graph):
    before = set(graph)
    assert check(graph, DURING) == []
    assert set(graph) == before  # input untouched


def test_r1_two_statuses(graph):
    graph.add((DATA.Room_204, HOSP.status, Literal("OutOfOrder")))
    assert found(graph) == [("R1", DATA.Room_204)]


def test_r2_key_left_active_after_check_out(graph):
    check_out(graph)
    purge(graph)
    assert found(graph) == [("R2", DATA.MobileKey_441)]


def test_r3_missing_isolation(graph):
    graph.remove((DATA.Guest_VLAN_204, IOT.isolatedFrom, DATA.POS_VLAN))
    [finding] = check(graph, DURING)
    assert (finding.rule, finding.focus) == ("R3", DATA.Guest_VLAN_204)
    assert str(DATA.POS_VLAN) in finding.message


def test_r4_data_left_after_check_out(graph):
    check_out(graph)
    graph.set((DATA.MobileKey_441, IOT.isActive, Literal(False)))
    graph.remove((DATA.IDScan_8841, None, None))
    assert found(graph) == [("R4", DATA.PaymentToken_8841)]


@pytest.mark.parametrize(
    "at, clean",
    [
        ("2026-11-24T15:14:59Z", False),
        ("2026-11-24T15:15:00Z", True),
        ("2026-11-27T10:59:59Z", True),
        ("2026-11-27T11:00:00Z", False),
    ],
    ids=["before-check-in", "at-check-in", "before-end", "at-end"],
)
def test_r2_half_open_stay(graph, at, clean):
    expected = [] if clean else [("R2", DATA.MobileKey_441)]
    assert found(graph, datetime.fromisoformat(at)) == expected


def test_check_out_takes_effect_at_its_time(graph):
    check_out(graph, "2026-11-25T12:00:00Z")
    assert found(graph, datetime.fromisoformat("2026-11-25T11:59:59Z")) == []
    assert {rule for rule, _ in found(graph)} == {"R2", "R4"}


@pytest.mark.parametrize(
    "triple",
    [
        (DATA.MobileKey_441, IOT.issuedTo, DATA.guest_namesake),
        (DATA.Door_Lock_204, IOT.installedOnRoom, DATA.Room_205),
    ],
    ids=["other-guest", "other-room"],
)
def test_r2_wrong_guest_or_room(graph, triple):
    graph.set(triple)
    assert found(graph) == [("R2", DATA.MobileKey_441)]


def test_key_and_reservation_may_name_different_records_of_one_guest(graph):
    graph.set((DATA.MobileKey_441, IOT.issuedTo, DATA.guest_spa_jane))
    graph.set((DATA.res_8841, HOSP.forGuest, DATA.guest_booking_j_doe))
    assert check(graph, DURING) == []


@pytest.mark.parametrize(
    "rule, subject, predicate",
    [
        ("R1", DATA.Room_205, HOSP.status),
        ("R1", DATA.Room_205, RDF.type),
        ("R2", DATA.MobileKey_441, IOT.isActive),
        ("R2", DATA.MobileKey_441, IOT.issuedTo),
        ("R2", DATA.MobileKey_441, IOT.forReservation),
        ("R2", DATA.MobileKey_441, IOT.unlocksDevice),
        ("R2", DATA.MobileKey_441, RDF.type),
        ("R2", DATA.Door_Lock_204, IOT.installedOnRoom),
        ("R2", DATA.Door_Lock_204, RDF.type),
        ("R2", DATA.res_8841, HOSP.forGuest),
        ("R2", DATA.res_8841, HOSP.reservesRoom),
        ("R2", DATA.res_8841, HOSP.startsAt),
        ("R2", DATA.res_8841, HOSP.endsAt),
        ("R2", DATA.res_8841, RDF.type),
        ("R2", DATA.CheckIn_8841, MID.occurredAt),
        ("R2", DATA.CheckIn_8841, HOSP.executesReservation),
        ("R2", DATA.CheckIn_8841, RDF.type),
        ("R3", DATA.POS_VLAN, RDF.type),
        ("R3", DATA.Guest_VLAN_204, RDF.type),
        ("R4", DATA.IDScan_8841, HOSP.holdsDataFor),
        ("R4", DATA.IDScan_8841, RDF.type),
    ],
)
def test_a_missing_fact_is_a_finding(graph, rule, subject, predicate):
    graph.remove((subject, predicate, None))
    assert rule in {f.rule for f in check(graph, DURING)}


@pytest.mark.parametrize("predicate", [MID.occurredAt, HOSP.settlesReservation, RDF.type])
def test_an_incomplete_check_out_is_a_finding(graph, predicate):
    check_out(graph)
    purge(graph)
    graph.set((DATA.MobileKey_441, IOT.isActive, Literal(False)))
    assert check(graph, DURING) == []
    graph.remove((DATA.CheckOut_8841, predicate, None))
    assert "R2" in {f.rule for f in check(graph, DURING)}


@pytest.mark.parametrize(
    "value", [when("2026-11-24T15:00:00"), Literal("tomorrow")], ids=["naive", "string"]
)
def test_an_uncomparable_time_never_passes(graph, value):
    graph.set((DATA.res_8841, HOSP.startsAt, value))
    try:
        findings = check(graph, DURING)
    except ValueError:
        return
    assert "R2" in {f.rule for f in findings}


def test_findings_are_sorted(graph):
    graph.add((DATA.Room_205, HOSP.status, Literal("Occupied")))
    graph.add((DATA.Room_204, HOSP.status, Literal("Available")))
    graph.remove((DATA.Guest_VLAN_204, IOT.isolatedFrom, None))
    findings = check(graph, DURING)
    assert len(findings) == 4 and findings == sorted(findings)


def test_naive_check_time_is_refused(graph):
    with pytest.raises(ValueError):
        check(graph, DURING.replace(tzinfo=None))


def test_a_graph_with_nothing_to_check_is_refused(graph):
    graph.remove((None, RDF.type, HOSP.Room))
    with pytest.raises(ValueError):
        check(graph, DURING)


def test_r1_unknown_status(graph):
    graph.set((DATA.Room_204, HOSP.status, Literal("occupied")))
    assert found(graph) == [("R1", DATA.Room_204)]

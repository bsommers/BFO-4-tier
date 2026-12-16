"""T03 and T04: the seed data passes during the stay; each broken fixture gives its finding."""

from datetime import datetime
from pathlib import Path

import pytest
from rdflib import RDF, XSD, Literal, Namespace
from rdflib.plugins.sparql import processor

from ontology4tier.loader import load
from ontology4tier.rules import Finding, check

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


def add_second_stay(graph):
    """A second complete, clean stay next to the seed one, so each rule query has two focus nodes."""
    graph.add((DATA.guest_second, RDF.type, MID.Person))
    graph.add((DATA.Room_207, RDF.type, HOSP.Room))
    graph.add((DATA.Room_207, HOSP.roomNumber, Literal("207")))
    graph.add((DATA.Room_207, HOSP.status, Literal("Occupied")))
    graph.add((DATA.res_second, RDF.type, HOSP.Reservation))
    graph.add((DATA.res_second, HOSP.forGuest, DATA.guest_second))
    graph.add((DATA.res_second, HOSP.reservesRoom, DATA.Room_207))
    graph.add((DATA.res_second, HOSP.startsAt, when("2026-11-24T15:00:00Z")))
    graph.add((DATA.res_second, HOSP.endsAt, when("2026-11-27T11:00:00Z")))
    graph.add((DATA.CheckIn_second, RDF.type, HOSP.CheckInEvent))
    graph.add((DATA.CheckIn_second, MID.occurredAt, when("2026-11-24T15:15:00Z")))
    graph.add((DATA.CheckIn_second, HOSP.executesReservation, DATA.res_second))
    for item, kind in (
        (DATA.PaymentToken_second, HOSP.TemporaryPaymentToken),
        (DATA.IDScan_second, HOSP.IDVerificationScan),
    ):
        graph.add((item, RDF.type, kind))
        graph.add((item, HOSP.holdsDataFor, DATA.res_second))
    graph.add((DATA.Door_Lock_207, RDF.type, IOT.SmartLock))
    graph.add((DATA.Door_Lock_207, IOT.installedOnRoom, DATA.Room_207))
    graph.add((DATA.MobileKey_second, RDF.type, IOT.MobileKey))
    graph.add((DATA.MobileKey_second, IOT.unlocksDevice, DATA.Door_Lock_207))
    graph.add((DATA.MobileKey_second, IOT.forReservation, DATA.res_second))
    graph.add((DATA.MobileKey_second, IOT.issuedTo, DATA.guest_second))
    graph.add((DATA.MobileKey_second, IOT.isActive, Literal(True)))
    graph.add((DATA.Guest_VLAN_207, RDF.type, IOT.GuestVLAN))
    graph.add((DATA.Guest_VLAN_207, IOT.isolatedFrom, DATA.POS_VLAN))
    graph.add((DATA.Guest_VLAN_207, IOT.isolatedFrom, DATA.BackOffice_VLAN))


STAY_NODES = {
    "seed": {
        "key": DATA.MobileKey_441,
        "reservation": DATA.res_8841,
        "check_in": DATA.CheckIn_8841,
        "lock": DATA.Door_Lock_204,
        "vlan": DATA.Guest_VLAN_204,
        "token": DATA.PaymentToken_8841,
        "scan": DATA.IDScan_8841,
    },
    "second": {
        "key": DATA.MobileKey_second,
        "reservation": DATA.res_second,
        "check_in": DATA.CheckIn_second,
        "lock": DATA.Door_Lock_207,
        "vlan": DATA.Guest_VLAN_207,
        "token": DATA.PaymentToken_second,
        "scan": DATA.IDScan_second,
    },
}


def key_finding(stay, message):
    return Finding("R2", stay["key"], message)


def end_early(graph, stay):
    graph.set((stay["reservation"], HOSP.endsAt, when("2026-11-25T11:00:00Z")))
    return [key_finding(stay, "active, but no reservation covers this time")]


def check_in_late(graph, stay):
    graph.set((stay["check_in"], MID.occurredAt, when("2026-11-25T13:00:00Z")))
    return [key_finding(stay, "active, but the guest has not checked in")]


def checked_out(graph, stay):
    event = DATA.CheckOut_broken
    graph.add((event, RDF.type, HOSP.CheckOutEvent))
    graph.add((event, HOSP.settlesReservation, stay["reservation"]))
    graph.add((event, MID.occurredAt, when("2026-11-25T09:30:00Z")))
    return [
        key_finding(stay, "active, but the guest has checked out"),
        Finding("R4", stay["scan"], "still held after check-out"),
        Finding("R4", stay["token"], "still held after check-out"),
    ]


def other_guest(graph, stay):
    graph.set((stay["key"], IOT.issuedTo, DATA.guest_namesake))
    message = "active, but issued to someone other than the reservation's guest"
    return [key_finding(stay, message)]


def no_lock(graph, stay):
    graph.remove((stay["key"], IOT.unlocksDevice, None))
    return [key_finding(stay, "active, but it names no lock")]


def other_room(graph, stay):
    graph.set((stay["lock"], IOT.installedOnRoom, DATA.Room_205))
    return [key_finding(stay, f"active, but {stay['lock']} is not on the reserved room")]


def not_isolated(graph, stay):
    graph.remove((stay["vlan"], IOT.isolatedFrom, DATA.POS_VLAN))
    return [Finding("R3", stay["vlan"], f"not declared isolated from {DATA.POS_VLAN}")]


def routed(graph, stay):
    graph.add((stay["vlan"], IOT.routesTo, DATA.POS_VLAN))
    return [Finding("R3", stay["vlan"], f"has a route to {DATA.POS_VLAN}")]


def test_two_clean_stays_have_no_findings(graph):
    add_second_stay(graph)
    assert check(graph, DURING) == []


@pytest.mark.parametrize("name", ["seed", "second"])
@pytest.mark.parametrize(
    "broken",
    [
        end_early,
        check_in_late,
        checked_out,
        other_guest,
        no_lock,
        other_room,
        not_isolated,
        routed,
    ],
)
def test_each_sparql_constraint_reports_only_the_broken_stay(graph, broken, name):
    add_second_stay(graph)
    expected = broken(graph, STAY_NODES[name])
    assert check(graph, DURING) == sorted(expected)


def test_each_rule_query_is_parsed_once(graph, monkeypatch):
    add_second_stay(graph)
    parsed = []
    parse = processor.parseQuery

    def record(text):
        parsed.append(text)
        return parse(text)

    monkeypatch.setattr(processor, "parseQuery", record)
    check(graph, DURING)
    assert parsed and len(parsed) == len(set(parsed))

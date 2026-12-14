"""Apply a check-in or check-out event: a new graph with the side effects, or a refusal."""

import json
import re
from collections.abc import Callable
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import NamedTuple

from rdflib import RDF, RDFS, XSD, Graph, Literal, Namespace, URIRef

from ontology4tier.identity import canonical
from ontology4tier.rules import Finding, check

DATA = Namespace("https://example.org/o4t/data#")
HOSP = Namespace("https://example.org/o4t/hosp#")
IOT = Namespace("https://example.org/o4t/iot#")
MID = Namespace("https://example.org/o4t/mid#")

MAX_BYTES = 64 * 1024
# Event values only ever become these shapes, never text inside Turtle or SPARQL.
NAME = re.compile(r"[A-Za-z0-9_]{1,64}")
FIELDS = {
    "check_in": {"type", "reservation", "guest", "room", "at"},
    "check_out": {"type", "reservation", "at"},
}


class Event(NamedTuple):
    type: str
    reservation: str
    at: datetime
    guest: str | None = None
    room: str | None = None


class RuleViolation(Exception):
    def __init__(self, findings: list[Finding]) -> None:
        super().__init__("; ".join(f"{f.rule}: {f.message}" for f in findings))
        self.findings = findings


def parse_event(raw: object) -> Event:
    """An Event from decoded JSON, or ValueError."""
    if not isinstance(raw, dict) or not isinstance(raw.get("type"), str):
        raise ValueError("an event is an object with a type")  # noqa: TRY004
    fields = FIELDS.get(raw["type"])
    if fields is None:
        raise ValueError("event type must be check_in or check_out")
    if set(raw) != fields:
        raise ValueError(f"a {raw['type']} event has exactly: {', '.join(sorted(fields))}")
    for field in fields - {"type", "at"}:
        if not isinstance(raw[field], str) or not NAME.fullmatch(raw[field]):
            raise ValueError(f"{field} must be letters, digits or underscores")
    if not isinstance(raw["at"], str):
        raise ValueError("at must be a time")  # noqa: TRY004
    at = datetime.fromisoformat(raw["at"])
    if at.utcoffset() is None:
        raise ValueError("time needs a timezone")
    return Event(**(raw | {"at": at}))


def _unique_keys(pairs: list) -> dict:
    keys = [key for key, _ in pairs]
    if len(set(keys)) != len(keys):
        raise ValueError("the same key appears twice")
    return dict(pairs)


def read_event(path: Path) -> Event:
    with Path(path).open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError(f"event file larger than {MAX_BYTES} bytes")
    try:
        raw = json.loads(data.decode("utf-8"), object_pairs_hook=_unique_keys)
    except RecursionError as error:
        raise ValueError("event file is nested too deeply") from error
    return parse_event(raw)


def to_turtle(graph: Graph) -> str:
    """Turtle that reads back as the same graph, or ValueError."""
    text = graph.serialize(format="turtle")
    if set(Graph().parse(data=text, format="turtle")) != set(graph):
        raise ValueError("the result cannot be written as Turtle without changing it")
    return text


def apply(graph: Graph, event: Event) -> Graph:
    """The graph after the event. The input is never changed.

    Returns an unchanged copy if the event is already recorded. Raises RuleViolation if the
    rules refuse it, and ValueError if it names something that does not exist.
    """
    new = Graph()
    for prefix, namespace in graph.namespaces():
        new.bind(prefix, namespace)
    new += graph

    reservation = DATA[event.reservation]
    if (reservation, RDF.type, HOSP.Reservation) not in graph:
        raise ValueError(f"unknown reservation {event.reservation}")
    room = graph.value(reservation, HOSP.reservesRoom, any=False)
    booked = graph.value(reservation, HOSP.forGuest, any=False)
    if room is None or booked is None:
        raise ValueError(f"{event.reservation} has no room or no guest")
    handler = _check_in if event.type == "check_in" else _check_out
    return handler(graph, new, event, reservation, room, booked)


def _recorded(
    graph: Graph, kind: URIRef, link: URIRef, reservation: URIRef
) -> list[datetime | None]:
    times = []
    for record in graph.subjects(link, reservation):
        if (record, RDF.type, kind) in graph:
            time = graph.value(record, MID.occurredAt)
            times.append(None if time is None else time.toPython())
    return times


def _refuse(rule: str, focus: URIRef, message: str) -> RuleViolation:
    return RuleViolation([Finding(rule, focus, message)])


def _fresh(graph: Graph, name: str) -> URIRef:
    node = DATA[name]
    if (node, None, None) in graph:
        raise ValueError(f"{name} already exists")
    return node


def _time(at: datetime) -> Literal:
    return Literal(at.isoformat(), datatype=XSD.dateTime)


def _log(new: Graph, name: str, record: URIRef, references: list[URIRef]) -> None:
    entry = _fresh(new, name)
    new.add((entry, RDF.type, MID.AuditLog))
    new.add((entry, MID.records, record))
    for item in references:
        new.add((entry, MID.references, item))


def _devices(graph: Graph, kind: URIRef, link: URIRef, room: URIRef) -> list[URIRef]:
    return sorted(d for d in graph.subjects(link, room) if (d, RDF.type, kind) in graph)


def _accept(graph: Graph, new: Graph, at: datetime, touched: set[URIRef]) -> Graph:
    """Refuse if the event causes a finding, or leaves one on something it changed."""
    before = set(check(graph, at))
    bad = [f for f in check(new, at) if f not in before or f.focus in touched]
    if bad:
        raise RuleViolation(bad)
    return new


def _vlan(new: Graph, number: str) -> URIRef:
    if not (number.isascii() and number.isdigit() and 1 <= int(number) <= 4094):
        raise ValueError(f"room number {number!r} cannot be used as a VLAN id")
    vlan = DATA[f"Guest_VLAN_{number}"]
    # An existing VLAN is used as it is: check-in must not paper over a fault in it.
    if (vlan, None, None) not in new:
        new.add((vlan, RDF.type, IOT.GuestVLAN))
        new.add((vlan, IOT.vlanID, Literal(int(number))))
        for cls in new.transitive_subjects(RDFS.subClassOf, IOT.RestrictedVLAN):
            for restricted in new.subjects(RDF.type, cls):
                new.add((vlan, IOT.isolatedFrom, restricted))
    return vlan


def _check_in(
    graph: Graph,
    new: Graph,
    event: Event,
    reservation: URIRef,
    room: URIRef,
    booked: URIRef,
) -> Graph:
    number = str(graph.value(room, HOSP.roomNumber, any=False))
    if event.room != number:
        if not any(graph.subjects(HOSP.roomNumber, Literal(event.room))):
            raise ValueError(f"unknown room {event.room}")
        raise ValueError(f"{event.reservation} is for room {number}, not {event.room}")
    guest = DATA[event.guest]
    if (guest, RDF.type, MID.Person) not in graph:
        raise ValueError(f"unknown guest {event.guest}")
    same: Callable = canonical(graph)
    right_guest = same(guest) == same(booked)

    earlier = _recorded(graph, HOSP.CheckInEvent, HOSP.executesReservation, reservation)
    if earlier == [event.at] and right_guest:
        return new
    if earlier:
        raise _refuse("R2", reservation, "already checked in by a different event")
    if _recorded(graph, HOSP.CheckOutEvent, HOSP.settlesReservation, reservation):
        raise _refuse("R2", reservation, "already checked out")
    status = str(graph.value(room, HOSP.status, any=False))
    if status != "Available":
        raise _refuse("R1", room, f"the room is {status}, not Available")
    if not right_guest:
        raise _refuse("R2", reservation, "the guest is not the one who booked")

    suffix = event.reservation.removeprefix("res_")
    record = _fresh(new, f"CheckIn_{suffix}")
    new.add((record, RDF.type, HOSP.CheckInEvent))
    new.add((record, MID.occurredAt, _time(event.at)))
    new.add((record, HOSP.executesReservation, reservation))
    new.set((room, HOSP.status, Literal("Occupied")))

    key = _fresh(new, f"MobileKey_{suffix}")
    new.add((key, RDF.type, IOT.MobileKey))
    new.add((key, IOT.forReservation, reservation))
    new.add((key, IOT.issuedTo, guest))
    new.add((key, IOT.isActive, Literal(True)))
    for lock in _devices(graph, IOT.SmartLock, IOT.installedOnRoom, room):
        new.add((key, IOT.unlocksDevice, lock))

    for thermostat in _devices(graph, IOT.HVACController, IOT.controlsRoom, room):
        new.set((thermostat, IOT.mode, Literal("Comfort")))
        new.set((thermostat, IOT.targetTempCelsius, Literal(Decimal("21.0"))))
    for lighting in _devices(graph, IOT.LightingSystem, IOT.controlsRoom, room):
        new.set((lighting, IOT.activeScene, Literal("Welcome")))

    vlan = _vlan(new, number)
    new.add((guest, IOT.assignedToVLAN, vlan))
    _log(new, f"AuditLog_CheckIn_{suffix}", record, [key, vlan])
    return _accept(graph, new, event.at, {room, key, vlan, reservation, record})


def _check_out(
    graph: Graph,
    new: Graph,
    event: Event,
    reservation: URIRef,
    room: URIRef,
    booked: URIRef,
) -> Graph:
    earlier = _recorded(graph, HOSP.CheckOutEvent, HOSP.settlesReservation, reservation)
    if earlier == [event.at]:
        return new
    if earlier:
        raise _refuse("R2", reservation, "already checked out by a different event")
    arrivals = _recorded(graph, HOSP.CheckInEvent, HOSP.executesReservation, reservation)
    if not any(time is not None and time <= event.at for time in arrivals):
        raise _refuse("R2", reservation, "not checked in at this time")

    suffix = event.reservation.removeprefix("res_")
    record = _fresh(new, f"CheckOut_{suffix}")
    new.add((record, RDF.type, HOSP.CheckOutEvent))
    new.add((record, MID.occurredAt, _time(event.at)))
    new.add((record, HOSP.settlesReservation, reservation))
    new.set((room, HOSP.status, Literal("Dirty")))

    keys = sorted(graph.subjects(IOT.forReservation, reservation))
    for key in keys:
        new.set((key, IOT.isActive, Literal(False)))
    for thermostat in _devices(graph, IOT.HVACController, IOT.controlsRoom, room):
        new.set((thermostat, IOT.mode, Literal("Eco")))
    for lighting in _devices(graph, IOT.LightingSystem, IOT.controlsRoom, room):
        new.set((lighting, IOT.activeScene, Literal("Off")))

    # End the guest's leases on this room's network, under every record of that guest.
    number = str(graph.value(room, HOSP.roomNumber, any=False))
    vlan = DATA[f"Guest_VLAN_{number}"]
    same: Callable = canonical(graph)
    for person in list(new.subjects(IOT.assignedToVLAN, vlan)):
        if same(person) == same(booked):
            new.remove((person, IOT.assignedToVLAN, vlan))

    for item in list(new.subjects(HOSP.holdsDataFor, reservation)):
        new.remove((item, None, None))
        new.remove((None, None, item))

    references = list(keys)
    if (vlan, None, None) in graph:
        references.append(vlan)
    _log(new, f"AuditLog_CheckOut_{suffix}", record, references)
    return _accept(graph, new, event.at, {room, reservation, record, *keys})

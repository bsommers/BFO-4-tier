"""Lesson 6: the check-out is on record, and what the stay held must follow it."""

from datetime import UTC, datetime
from pathlib import Path

from rdflib import RDF, Graph, Literal, Namespace

from ontology4tier.loader import LoadError
from ontology4tier.model import load_model
from ontology4tier.rules import check

AFTER = datetime(2026, 11, 28, 0, 0, tzinfo=UTC)
MID = Namespace("https://example.org/o4t/mid#")
HOSP = Namespace("https://example.org/o4t/hosp#")
IOT = Namespace("https://example.org/o4t/iot#")
DATA = Namespace("https://example.org/o4t/data#")
# The exercise adds the record, deletes the two temporary items and turns the key off.
DIFFERS_ABOUT = [
    "https://example.org/o4t/data#CheckOut_8841",
    "https://example.org/o4t/data#PaymentToken_8841",
    "https://example.org/o4t/data#IDScan_8841",
    "https://example.org/o4t/data#MobileKey_441",
]


def load_work(work: Path) -> Graph:
    try:
        graph, _ = load_model(overlay=work)
    except (LoadError, ValueError) as problem:
        raise AssertionError(f"your files do not load: {problem}") from None
    return graph


def test_exercise(work: Path) -> None:
    graph = load_work(work)

    # The record of what happened stays: the rules would also pass if it were deleted.
    record = DATA.CheckOut_8841
    assert (record, RDF.type, HOSP.CheckOutEvent) in graph, (
        "data:CheckOut_8841 is gone or is not a hosp:CheckOutEvent; keep the record of the check-out"
    )
    assert (record, HOSP.settlesReservation, DATA.res_8841) in graph, (
        "data:CheckOut_8841 must settle data:res_8841"
    )
    assert len(list(graph.objects(record, MID.occurredAt))) == 1, (
        "data:CheckOut_8841 needs exactly one mid:occurredAt"
    )

    # The key is switched off, not removed.
    assert (DATA.MobileKey_441, RDF.type, IOT.MobileKey) in graph, "data:MobileKey_441 is gone"
    active = list(graph.objects(DATA.MobileKey_441, IOT.isActive))
    assert active == [Literal(False)], (
        f"data:MobileKey_441 needs exactly one iot:isActive, false; it has {[str(a) for a in active]}"
    )

    # The temporary data is gone, whatever way it was mentioned.
    for item in (DATA.PaymentToken_8841, DATA.IDScan_8841):
        assert (item, None, None) not in graph and (None, None, item) not in graph, (
            f"{item} is still in the data after check-out"
        )

    findings = check(graph, AFTER)
    assert not findings, f"the rules report: {[(f.rule, str(f.focus)) for f in findings]}"

"""T14: checking and exporting 5,000 instances through the command line takes under 30 s."""

import json
import os
import shutil
import subprocess
import time

from rdflib import RDF, Graph

from ontology4tier.export import MAX_EDGES, MAX_NODES

STAYS = 556  # nine instances each: 5,004
BUDGET_SECONDS = 30
AT = "2026-11-25T12:00:00Z"
DATA = "https://example.org/o4t/data#"

HEADER = """\
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix mid: <https://example.org/o4t/mid#> .
@prefix hosp: <https://example.org/o4t/hosp#> .
@prefix iot: <https://example.org/o4t/iot#> .
@prefix voc: <https://example.org/o4t/vocab#> .
@prefix data: <https://example.org/o4t/data#> .
"""

# One complete stay, in the shape of data/hotel-ops.ttl and data/smart-building.ttl at a time
# inside the stay: checked in, not checked out, the key issued to the guest for the lock on the room.
STAY = """
data:guest_{n} a mid:Person ;
    rdfs:label "Guest {n}" ;
    mid:bearerOf data:GuestRole_{n} .
data:GuestRole_{n} a hosp:GuestRole .
data:Room_{n} a hosp:Room ;
    hosp:roomNumber "{n}" ;
    hosp:status "Occupied" .
data:res_{n} a hosp:Reservation ;
    hosp:forGuest data:guest_{n} ;
    hosp:reservesRoom data:Room_{n} ;
    hosp:startsAt "2026-11-24T15:00:00Z"^^xsd:dateTime ;
    hosp:endsAt "2026-11-27T11:00:00Z"^^xsd:dateTime .
data:CheckIn_{n} a hosp:CheckInEvent ;
    mid:occurredAt "2026-11-24T15:15:00Z"^^xsd:dateTime ;
    hosp:executesReservation data:res_{n} .
data:PaymentToken_{n} a hosp:TemporaryPaymentToken ;
    mid:taggedWith voc:PaymentData ;
    hosp:holdsDataFor data:res_{n} .
data:IDScan_{n} a hosp:IDVerificationScan ;
    mid:taggedWith voc:IdentityData ;
    hosp:holdsDataFor data:res_{n} .
data:Lock_{n} a iot:SmartLock ;
    iot:installedOnRoom data:Room_{n} .
data:MobileKey_{n} a iot:MobileKey ;
    iot:unlocksDevice data:Lock_{n} ;
    iot:forReservation data:res_{n} ;
    iot:issuedTo data:guest_{n} ;
    iot:isActive true .
"""


def test_t14_check_and_export_5000_instances(tmp_path):
    """Times the installed `o4t` command in subprocesses: what a user waits for."""
    command = shutil.which("o4t")
    assert command, "o4t is not installed"
    data = tmp_path / "data"
    data.mkdir()
    source = HEADER + "".join(STAY.format(n=1000 + i) for i in range(STAYS))
    (data / "stays.ttl").write_text(source, encoding="utf-8")
    graph = Graph().parse(data=source, format="turtle")
    typed = {s for s in graph.subjects(RDF.type) if str(s).startswith(DATA)}
    assert len(typed) >= 5000
    out = tmp_path / "scene.json"

    def run(*args):
        return subprocess.run(
            [command, *args],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            check=False,
            timeout=120,
        )

    started = time.perf_counter()
    checked = run("check", "--at", AT, "--data", str(data))
    exported = run("export", "--data", str(data), "--out", str(out))
    elapsed = time.perf_counter() - started

    print(
        f"T14: {len(typed)} instances, check + export took {elapsed:.1f} s on {os.cpu_count()} cores,"
        f" 1-minute load {os.getloadavg()[0]:.2f}"
    )
    assert checked.returncode == 0, checked.stderr
    assert "no findings" in checked.stdout
    assert exported.returncode == 0, exported.stderr
    doc = json.loads(out.read_text(encoding="utf-8"))
    assert len(doc["nodes"]) <= MAX_NODES
    assert len(doc["edges"]) <= MAX_EDGES
    assert elapsed < BUDGET_SECONDS

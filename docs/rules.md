# Rules

[← Documentation](README.md)

The rules are SHACL shapes in `shapes/hotel.shacl.ttl`. A shape's name starts with its rule, which
is how a finding gets its `R1`-`R4` label.

| Rule | Holds when |
|---|---|
| R1 | every room has exactly one status: `Available`, `Occupied`, `Dirty` or `OutOfOrder` |
| R2 | every active key is entitled at the checked time |
| R3 | every guest VLAN is declared isolated from every restricted VLAN and has no route to one |
| R4 | no payment token or ID scan is held for a checked-out reservation |

## R2 in detail

A key whose `iot:isActive` is not `false` needs all of:

- a reservation covering the time, `startsAt <= at < endsAt`;
- a check-in of that reservation at or before the time;
- no check-out at or before the time (a check-out without a time counts);
- `issuedTo` equal to the reservation's guest;
- at least one lock, and every lock it names on the reserved room.

![When a mobile key may stay active](diagrams/key-entitlement-state.svg)

R2 also reports incomplete facts: a key without exactly one boolean `isActive`, a lock without
exactly one room, a reservation without one guest, room, start and end, and a check-in or check-out
without one reservation and one time.

## R3 in detail

Every VLAN involved must be typed as guest or restricted. A network a person is assigned to must be
a guest VLAN. `routesTo` is followed transitively, so an indirect route through another VLAN is
found even while `isolatedFrom` still claims separation.

## R4 in detail

Temporary data must name exactly one reservation. After that reservation's check-out, the record
must be gone from the data.

## Guest records

Records are [merged](identity-and-access.md) before checking, so a key and a reservation may name
different records of the same person.

## What a finding looks like

```text
R2 data:MobileKey_441: active, but no reservation covers this time
```

Findings are sorted and de-duplicated. From Python:

```python
from datetime import datetime
from pathlib import Path

from ontology4tier.loader import load
from ontology4tier.rules import check

graph = load(sorted(Path("ontology").glob("*.ttl")) + sorted(Path("data").glob("*.ttl")))
for finding in check(graph, datetime.fromisoformat("2026-11-28T00:00:00Z")):
    print(finding.rule, finding.focus, finding.message)
```

`check` raises `ValueError` when it cannot make the check.

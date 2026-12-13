# Identity and access

[← Documentation](README.md)

## Guest merging

`merge_guests(graph)` returns a new graph. Records sharing a non-blank `hosp:loyaltyNumber` become
one, under the alphabetically lowest of their IRIs. Names are never compared.

In the sample data `guest_jane_doe`, `guest_booking_j_doe` and `guest_spa_jane` share `LN-1001`, so
they become `guest_booking_j_doe`. `guest_namesake`, also labelled "Jane Doe", has `LN-2002` and
stays separate.

## Who can open a room

`who_can_open(graph, room, at)` returns `Grant(guest, key, lock)` tuples from
`queries/who_can_open.rq`. A grant needs a lock on the room, an active key for it, a reservation for
that guest and room covering `at`, a check-in by `at` and no check-out.

It raises `ValueError` for a time without a timezone or an unknown room. It has no command yet.

It reports **entitlement**. A key still marked active without one is not listed; that is rule
[R2](rules.md)'s finding.

It does **not** merge records itself. `check` merges first, so merge before querying if a key and
its reservation might name different records. The answer then names the surviving IRI:

```bash
uv run python - <<'PY'
from datetime import datetime
from pathlib import Path

from rdflib import Namespace

from ontology4tier.access import who_can_open
from ontology4tier.identity import merge_guests
from ontology4tier.loader import load

DATA = Namespace("https://example.org/o4t/data#")
graph = load(sorted(Path("ontology").glob("*.ttl")) + sorted(Path("data").glob("*.ttl")))
at = datetime.fromisoformat("2026-11-25T12:00:00Z")
for grant in who_can_open(merge_guests(graph), DATA.Room_204, at):
    print(*(term.n3(graph.namespace_manager) for term in grant))
PY
```

```text
data:guest_booking_j_doe data:MobileKey_441 data:Door_Lock_204
```

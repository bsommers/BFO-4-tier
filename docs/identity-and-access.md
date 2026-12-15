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

It raises `ValueError` for a time without a timezone or an unknown room.

It reports **entitlement**. A key still marked active without one is not listed; that is rule
[R2](rules.md)'s finding.

It merges guest records itself, exactly as `check` does, so a key and its reservation may name
different records of the same person. The query runs on the merged graph, and each grant names the
record the key was issued to, not the surviving IRI. Records are merged only on a shared, non-blank
loyalty number.

The command asks it:

```bash
uv run o4t who-can-open Room_204 --at 2026-11-25T12:00:00Z
```

```text
data:guest_jane_doe data:MobileKey_441 data:Door_Lock_204
```

In the sample data the key and the reservation both name `guest_jane_doe`, so the line shows that
record. If the reservation named `guest_booking_j_doe` instead, the shared `LN-1001` would still
make them one guest and the same line would appear; the grant always names the record the key was
issued to. With a time outside the stay, or after check-out, the command prints `no one`.

Like `check`, the command continues from `output/state/state.ttl` when an earlier `apply` left one,
and `--fresh` ignores it. See [Running](running.md#where-the-instances-come-from).

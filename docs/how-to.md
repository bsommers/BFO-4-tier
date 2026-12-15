# How-to

[← Documentation](README.md)

Each recipe works on a copy, so `data/` stays clean. Run from the repository root.

## Set up a scratch copy

```bash
rm -rf output/scratch && cp -r data output/scratch
```

`output/` is ignored by git. Repeat this before each recipe.

## Find a room with two statuses (R1)

```bash
sed -i 's/hosp:status "Available" \./hosp:status "Available", "Occupied" ./' output/scratch/hotel-ops.ttl
uv run o4t check --at 2026-11-25T12:00:00Z --data output/scratch
```

```text
R1 data:Room_205: a room needs exactly one status: Available, Occupied, Dirty or OutOfOrder
```

(`sed -i` as written is GNU sed.)

![Terminal: R1 finding for Room 205](assets/examples/two-statuses.svg)

## Check out and forget to clean up (R2, R4)

```bash
cat >> output/scratch/hotel-ops.ttl <<'TTL'

data:CheckOut_8841 a hosp:CheckOutEvent ;
    mid:occurredAt "2026-11-25T09:30:00Z"^^xsd:dateTime ;
    hosp:settlesReservation data:res_8841 .
TTL
uv run o4t check --at 2026-11-25T12:00:00Z --data output/scratch
```

```text
R2 data:MobileKey_441: active, but the guest has checked out
R4 data:IDScan_8841: still held after check-out
R4 data:PaymentToken_8841: still held after check-out
```

To fix it, set `iot:isActive false` in `smart-building.ttl` and delete the `PaymentToken_8841` and
`IDScan_8841` records from `hotel-ops.ttl`.

![Terminal: R2 and R4 findings after check-out](assets/examples/check-out.svg)

## Lose a network isolation claim (R3)

```bash
sed -i 's/data:POS_VLAN, data:BackOffice_VLAN \./data:BackOffice_VLAN ./' output/scratch/security-network.ttl
uv run o4t check --at 2026-11-25T12:00:00Z --data output/scratch
```

```text
R3 data:Guest_VLAN_204: not declared isolated from https://example.org/o4t/data#POS_VLAN
```

![Terminal: R3 finding for the guest VLAN](assets/examples/isolation.svg)

## Feed it bad input

Rename the reservation a key points at. Nothing is checked and the exit code is `2`.

![Terminal: unknown term error, exit 2](assets/examples/bad-input.svg)

## Ask who can open a room

```bash
uv run o4t who-can-open Room_204 --at 2026-11-25T12:00:00Z
```

```text
data:guest_jane_doe data:MobileKey_441 data:Door_Lock_204
```

Each line is a guest, the key issued to that guest and the lock it opens. Try a time after the
stay and it prints `no one`. See [Identity and access](identity-and-access.md#who-can-open-a-room).

## Export the model and open it in the visualizer

```bash
uv run o4t export
```

```text
exported: 81 nodes, 117 edges -> output/hotel-4tier.json
```

Open the separate ontology graph visualizer and load `output/hotel-4tier.json` with its file
button. The four tiers appear with the rules R1-R4 as a fifth group of shapes. Export reads
`data/`, not the state of earlier events, unless you pass `--data output/state`.

## Run events one after another

```bash
uv run o4t apply events/check-in-8850.json
uv run o4t apply events/check-out-8841.json
uv run o4t check --at 2026-11-27T12:00:00Z
```

Each command continues from `output/state/state.ttl`, and says so on standard error.

## Go back to the seed data

```bash
uv run o4t check --at 2026-11-25T12:00:00Z --fresh
```

`--fresh` ignores the state file for one command and leaves it in place. To make every command
start from `data/` again, delete the folder: `rm -rf output/state`.

## Try your own files

Put them in a folder with `ontology/` and `data/` inside, then pass the folder:

```bash
uv run o4t check --at 2026-11-25T12:00:00Z --overlay my-work
```

A file with the same name as one in the repository replaces it; a new name is added. The overlay
is read from the seed data, not the state file, and the repository's own files are not changed.

## Run the check in CI

This repository has no CI workflow. A step for one could be:

```yaml
- run: uv sync --locked
- run: scripts/verify.sh
- run: uv run o4t check --at 2026-11-25T12:00:00Z
```

Exit `1` and `2` both fail the step. Keep them distinct if you script around them: `2` means nothing
was verified.

## Debug a failing run

There is no telemetry or log level. Read the `error:` line, which names the file for load errors.
For test failures read `target/verify/<stage>/fail.txt`, then `log` beside it.

## Troubleshooting

| Message or symptom | Cause | Remedy |
|---|---|---|
| `time needs a timezone` | `--at` has no `Z` or offset | add one |
| `<file>: time without a timezone, or not a time` | an `xsd:dateTime` in the data | add `Z`, fix the date |
| `<file>: unknown term ...` | a reference to something no file describes | fix the name or describe it |
| `<file>: value does not fit datatype` | for example `"yes"^^xsd:boolean` | use a valid value |
| `no .ttl files in ...` | wrong `--data` path | point at the instance directory |
| `nothing to check: the data has no rooms` | no `hosp:Room` in the data | include the room records |
| `is used as ... but is not typed as one` | a missing `a` statement | add the type |
| `o4t is not installed` in tests | environment not synced | `uv sync` |
| `using state file output/state/state.ttl ...` on standard error | an earlier `apply` left a state file, and this command continues from it | add `--fresh`, or `rm -rf output/state` |
| `argument --data: not allowed with argument --fresh` | both options given | use one of them |
| `overlay is not a directory: ...` | wrong `--overlay` path | point at the folder that holds `ontology/` or `data/` |
| `... holds .ttl files at its top level; use ontology/ or data/` | files placed directly in the overlay folder | move them into `ontology/` or `data/` |
| `no .ttl files in .../ontology or .../data` | the overlay folder is empty | add at least one `.ttl` file |
| `unknown room ...` or `not a room name: ...` | `who-can-open` was given a name the data does not have | use a name like `Room_204` |
| `error: state.ttl: ...` | the state file is damaged | `rm -rf output/state` |

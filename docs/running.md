# Running

[← Documentation](README.md)

## Prerequisites

- Python 3.12 or later
- [uv](https://docs.astral.sh/uv/)
- git, and a checkout of this repository
- Bash, for `scripts/verify.sh`

## Install

```bash
uv sync
uv run o4t --help
```

`uv sync` creates `.venv/` in the checkout, with the runtime and development dependencies from
`uv.lock`. There is no global or prefix install, no configuration file and no authentication.

## Commands

```text
uv run o4t check --at TIME [--data DIR | --fresh] [--overlay DIR]
uv run o4t who-can-open ROOM --at TIME [--data DIR | --fresh] [--overlay DIR]
uv run o4t apply EVENT.json [--data DIR | --fresh] [--out DIR]
uv run o4t export [--out FILE] [--data DIR] [--overlay DIR]
```

| Flag | Commands | Required | Default | Meaning |
|---|---|---|---|---|
| `--at TIME` | `check`, `who-can-open` | yes | none | ISO 8601 time with `Z` or an offset |
| `ROOM` | `who-can-open` | yes | none | room name, for example `Room_204` |
| `--data DIR` | all | no | see "Where the instances come from" | directory of `*.ttl` instance files; not recursive |
| `--fresh` | `check`, `who-can-open`, `apply` | no | off | start from the repository's `data/`, ignoring the state file |
| `--overlay DIR` | `check`, `who-can-open`, `export` | no | none | learner files that replace or add to the model |
| `--out FILE` | `export` | no | `output/hotel-4tier.json` | file to write |
| `-h`, `--help` | all | no | | usage; exits `0` |

`--data` and `--fresh` cannot be used together (exit `2`).

The ontology and the rules come from the repository's `ontology/` directory. `--data` replaces only
tier 4, and `--overlay` can replace or add files in any tier.

## Where the instances come from

`check`, `who-can-open` and `apply` choose the instance files in this order:

1. `--data DIR`, if given.
2. The repository's `data/`, if `--fresh` or `--overlay` is given.
3. `output/state/state.ttl`, if an earlier `apply` left one.
4. The repository's `data/`.

When the state file is used the command says so on standard error, and nothing else changes:

```text
using state file output/state/state.ttl (--fresh to ignore it)
```

To go back to the seed data, add `--fresh` to a command, or delete `output/state/`. `export` never
reads the state file; it reads `data/` unless you give `--data`. A state file that cannot be read
is an error (exit `2`); the command does not fall back to `data/`.

## Who can open a room

```bash
uv run o4t who-can-open Room_204 --at 2026-11-25T12:00:00Z
```

```text
data:guest_jane_doe data:MobileKey_441 data:Door_Lock_204
```

Each line is `guest key lock`. The guest is the record the key was issued to. Records that share a
loyalty number count as one guest, as in `check`. With no entitlement it prints `no one` and still
exits `0`. [Identity and access](identity-and-access.md#who-can-open-a-room) has the rules.

## Overlay

`--overlay DIR` loads a learner's own files on top of the repository's. The directory holds an
`ontology/` folder, a `data/` folder or both, with `*.ttl` files in them:

```text
my-work/
  ontology/   tier files; a file with the same name replaces the repository's
  data/       instance files; a file with the same name replaces the repository's
```

A file with a new name is added. An overlay with `.ttl` files at its top level, one that is not a
directory, or one with no `.ttl` files in `ontology/` or `data/` is an error (exit `2`).

```bash
uv run o4t check --at 2026-11-25T12:00:00Z --overlay my-work
```

## Export

```bash
uv run o4t export
```

```text
exported: 81 nodes, 117 edges -> output/hotel-4tier.json
```

`export` writes the four tiers, plus the rule shapes R1-R4, as a scene file (`schemaVersion`
1.0.0, described by `schemas/scene-1.0.0.schema.json`). The separate ontology graph visualizer
displays it: load the file with its file button. No rule is checked and the findings are not in the
file. The same files give the same bytes. The command refuses a model over the visualizer's limits
of 10,000 nodes, 40,000 edges or 10 MB (exit `2`). `--out FILE` chooses another file; its folder
is created if needed.

## Events

`apply` reads one JSON object. Every field is required and no other field is allowed.

```json
{"type": "check_in", "reservation": "res_8850", "guest": "guest_sam_rivera",
 "room": "205", "at": "2026-11-25T15:30:00Z"}
{"type": "check_out", "reservation": "res_8841", "at": "2026-11-27T10:30:00Z"}
```

| Flag | Required | Default | Meaning |
|---|---|---|---|
| `--data DIR` | no | see "Where the instances come from" | instances to start from |
| `--fresh` | no | off | start from the repository's `data/` |
| `--out DIR` | no | `output/state/` | receives `state.ttl`; may not hold other `.ttl` files |

The input files are never changed. `state.ttl` holds the whole of tier 4 after the event, and the
next command continues from it without any option:

```bash
uv run o4t apply events/check-in-8850.json
uv run o4t apply events/check-out-8841.json
uv run o4t check --at 2026-11-27T12:00:00Z
```

```text
applied: check_in res_8850 -> output/state/state.ttl
using state file output/state/state.ttl (--fresh to ignore it)
applied: check_out res_8841 -> output/state/state.ttl
using state file output/state/state.ttl (--fresh to ignore it)
no findings
```

| Event | Effects |
|---|---|
| `check_in` | room `Occupied`; new mobile key for the room's lock; thermostat `Comfort` 21.0; lighting `Welcome`; guest assigned to the room's guest VLAN; audit entry |
| `check_out` | keys revoked; room `Dirty`; thermostat `Eco`; lighting `Off`; VLAN lease ended; payment tokens and ID scans purged; audit entry |

An event is refused, and nothing is written, if the room is not `Available` for a check-in, or if
the result would break a rule. Sending a recorded event again prints `already applied`.

## Output and exit codes

Findings go to standard output, one per line, as `RULE focus: message`. Errors go to standard error
as `error: ...`.

| Code | Meaning | Examples |
|---|---|---|
| `0` | checked and clean, answered, applied or exported | `no findings`, a `who-can-open` answer or `no one`, `applied: ...`, `already applied: ...`, `exported: ...` |
| `1` | violations | any R1-R4 finding; a refused event |
| `2` | could not be done | missing `--at`, no timezone, bad file, unknown term, reservation, guest or room, no rooms, empty directory, `--data` with `--fresh`, a bad `--overlay`, an unreadable state file, a model over the export limits |

## Environment variables

The command reads none. `scripts/verify.sh` honours `PYTHON` only when choosing a host interpreter;
its stages run through `uv`.

## Verification

```bash
scripts/verify.sh --quick    # lint, smoke, unit
scripts/verify.sh            # every stage
scripts/verify.sh --list     # stage names and tiers
scripts/verify.sh --failed   # re-run what failed last time
scripts/verify.sh --report   # markdown report of the last run
```

It prints one `PASS` or `FAIL` line. Details are in `target/verify/`; start with
`target/verify/<stage>/fail.txt`, where `:` in a stage name becomes `_`. It exits `0` when all
stages pass, `1` on a failure and `2` on a usage error.

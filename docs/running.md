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
uv run o4t check --at TIME [--data DIR]
uv run o4t apply EVENT.json [--data DIR] [--out DIR]
```

| Flag | Required | Default | Meaning |
|---|---|---|---|
| `--at TIME` | yes | none | ISO 8601 time with `Z` or an offset |
| `--data DIR` | no | the repository's `data/` | directory of `*.ttl` instance files; not recursive |
| `-h`, `--help` | no | | usage; exits `0` |

The ontology and the rules always come from the repository. `--data` replaces only tier 4.

## Events

`apply` reads one JSON object. Every field is required and no other field is allowed.

```json
{"type": "check_in", "reservation": "res_8850", "guest": "guest_sam_rivera",
 "room": "205", "at": "2026-11-25T15:30:00Z"}
{"type": "check_out", "reservation": "res_8841", "at": "2026-11-27T10:30:00Z"}
```

| Flag | Required | Default | Meaning |
|---|---|---|---|
| `--data DIR` | no | the repository's `data/` | instances to start from |
| `--out DIR` | no | `output/state/` | receives `state.ttl`; may not hold other `.ttl` files |

The input files are never changed. `state.ttl` holds the whole of tier 4 after the event, so the
next command can read it:

```bash
uv run o4t apply events/check-in-8850.json
uv run o4t apply events/check-out-8841.json --data output/state
uv run o4t check --at 2026-11-27T12:00:00Z --data output/state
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
| `0` | checked and clean, or applied | `no findings`, `applied: ...`, `already applied: ...` |
| `1` | violations | any R1-R4 finding; a refused event |
| `2` | could not be done | missing `--at`, no timezone, bad file, unknown term, reservation, guest or room, no rooms, empty directory |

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

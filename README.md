![4-tier ontology: upper, middle, domain, instance](docs/assets/logo.png)

# 4-tier ontology demo

A small, runnable model of one hotel stay in four tiers: upper (BFO), middle, domain and instances.
It covers hotel operations, the devices in a room and the network behind them, and it checks four
safety rules against the facts. It is course material for a class on ontologies.

Browse it as a site: <https://bsommers.github.io/BFO-4-tier/>

![The software delivery ontology as four stacked tiers in the 3D visualizer](docs/assets/screenshots/software.webp)

| Follow one mobile key up the tiers | The hotel stack |
|---|---|
| ![Mobile Key 441 selected, its lineage lit through all four tiers](docs/assets/screenshots/inspect.webp) | ![The hotel stack in the 3D visualizer](docs/assets/screenshots/hotel.webp) |

Views from the companion [Ontology Graph Visualizer](https://github.com/bsommers/ontology-graph-visualizer),
which carries its own sample data, so its counts differ from this repository's.

<img src="docs/diagrams/tiers.svg" alt="One door lock followed up the four tiers" width="640">

**Status:** tiers 1-4, the loader, guest-record merging, rules R1-R4, the `o4t check`,
`o4t who-can-open`, `o4t apply` and `o4t export` commands, and a [class of seven
lessons](docs/class/README.md) with exercises and checks exist. The model holds and checks records;
it controls no lock, network or property system.

## Features

- A four-tier model in Turtle, with tests that no file refers to a higher tier.
- A loader that rejects a bad file whole: syntax errors, undescribed terms, times without a timezone.
- Four SHACL rules covering room status, mobile keys, network isolation and data purge.
- A SPARQL query for who may open a room at a given time, with guest records merged as `check` does, and an `o4t who-can-open` command for it.
- `o4t export`, which writes the model as a scene file for the companion visualizer.
- Events that chain: each `apply` writes `output/state/state.ttl` and later commands continue from it; `--fresh` starts again from `data/`.
- `--overlay DIR`, which loads your own `ontology/` and `data/` files over the repository's.
- Check-in and check-out events that update the graph, or are refused and change nothing.
- SKOS tags for data sensitivity, which no rule depends on.
- Guest records merged on a shared loyalty number, never on a name.

## Quickstart

Needs Python 3.12 or later and [uv](https://docs.astral.sh/uv/). Run from a checkout of this repository.

```bash
uv sync
uv run o4t check --at 2026-11-25T12:00:00Z   # during the stay: prints "no findings"
uv run o4t check --at 2026-11-28T00:00:00Z   # after it: the key is still active
uv run o4t apply events/check-in-206.json    # refused: the room is out of order
uv run o4t who-can-open Room_204 --at 2026-11-25T12:00:00Z   # data:guest_jane_doe data:MobileKey_441 data:Door_Lock_204
scripts/verify.sh                            # lint and tests
```

The second check prints:

```text
R2 data:MobileKey_441: active, but no reservation covers this time
```

![Terminal: the stale key finding after the stay](docs/assets/examples/stale-key.svg)

## Command reference

| Command | Meaning |
|---|---|
| `o4t check --at TIME` | Check rules R1-R4 at `TIME` (ISO 8601 with a timezone) |
| `o4t check --at TIME --data DIR` | Check the `*.ttl` instance files in `DIR` instead of the default |
| `o4t who-can-open ROOM --at TIME` | List `guest key lock` for the keys that open `ROOM` at `TIME`, or `no one` |
| `o4t apply EVENT.json` | Apply a check-in or check-out and write the result to `output/state/` |
| `o4t export [--out FILE]` | Write the scene file for the visualizer, by default `output/hotel-4tier.json` |
| `--fresh` (`check`, `who-can-open`, `apply`) | Start from `data/`, ignoring `output/state/state.ttl` |
| `--overlay DIR` (`check`, `who-can-open`, `export`) | Load `DIR/ontology/` and `DIR/data/` files over the repository's; the same name replaces |
| `o4t --help`, `o4t check --help`, `o4t who-can-open --help`, `o4t apply --help`, `o4t export --help` | Usage |

Without `--data` or `--fresh`, `check`, `who-can-open` and `apply` continue from the state file an
earlier `apply` left, and say so on standard error. Otherwise they read `data/`. `export` reads
`data/` unless given `--data`.

| Exit code | Meaning |
|---|---|
| `0` | Checked with no findings, answered, event applied, or exported |
| `1` | Rule violations; a refused event writes nothing |
| `2` | Could not be done: bad input, `--data` with `--fresh`, a bad overlay or an unreadable state file |

## Documentation

| Read | For |
|---|---|
| [Class](docs/class/README.md) | seven hands-on lessons, with exercises, solutions and checks |
| [Documentation hub](docs/README.md) | index and reading order |
| [User manual](docs/usermanual/README.md) | step-by-step chapters |
| [Purpose](docs/purpose.md) | why this exists, and what it does not protect against |
| [Architecture](docs/architecture.md) | how the parts fit |
| [Running](docs/running.md) | installation, commands, exit codes |
| [How-to](docs/how-to.md) | recipes and troubleshooting |
| [Ontology model](docs/ontology-model.md) | the tiers, classes and relationships |
| [Rules](docs/rules.md) | R1-R4 in detail |
| [Identity and access](docs/identity-and-access.md) | record merging and `who-can-open` |
| [Diagrams](docs/diagrams/README.md) | visual catalog |

## Articles

| Article | About |
|---|---|
| [What is a 4-tier ontology?](articles/what-is-a-4-tier-ontology.md) | the structure, using the hotel model |
| [Why you need a 4-tier ontology](articles/why-you-need-4-tier-ontology.md) | the case across IT, development and security |
| [Why four tiers in a hotel](articles/why-four-tiers-in-a-hotel.md) | one check-in, one mistake, one stale key and a new spa domain, with commands you can run |
| [A 4-tier ontology for software delivery](articles/a-4-tier-ontology-for-software-delivery.md) | a companion model: cloud, CI/CD, security, operations |
| [Tracing a release through a knowledge graph](articles/tracing-a-release-through-a-knowledge-graph.md) | what that graph can answer, and what it cannot |

## Layout

| Path | Holds |
|---|---|
| `ontology/` | tiers 1-3 in Turtle |
| `data/` | tier 4 instances: hotel, smart building, network |
| `shapes/` | rules R1-R4 as SHACL shapes |
| `queries/` | SPARQL queries |
| `src/ontology4tier/` | Python package |
| `tests/` | suites by tier |
| `scripts/` | verification runner; `make_brand.py` regenerates the logo and icons |
| `assets/`, `docs/assets/` | logo and icons |
| `docs/` | documentation; [plan](docs/plans/001-four-tier-demo.md) |
| `articles/` | articles |
| `spec/` | original notes and build specification |
| `events/` | example event files for `o4t apply` |
| `schemas/` | the JSON Schema of the scene file |
| `docs/class/` | the class: seven lessons, their exercise folders and checks |
| `output/` | generated files (the scene file, `state/`, lesson work folders), not tracked |

All people, rooms and numbers in the data are invented.

## License

[Apache License 2.0](LICENSE). The BFO terms this demo reuses come from
[Basic Formal Ontology](https://github.com/BFO-ontology/BFO-2020), published under CC BY 4.0, and
the third-party libraries and styles bundled for the site keep their own licenses.

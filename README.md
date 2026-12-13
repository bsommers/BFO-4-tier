# 4-tier ontology demo

Course material for a class on ontologies: a hotel, smart-building and network-security model in
four tiers (BFO, middle, domain, instances). The result will be viewable in
`ontology-graph-visualizer`, a separate repository.

**Status:** tiers 1-4, the loader, guest-record merging, the `who_can_open` query, rules R1-R4 and
the `o4t check` command exist (plan Tasks 1-3). No events or export yet, and `who_can_open` is not
on the command line.

## Layout

| Path | Holds |
|---|---|
| `spec/` | original notes and build specification |
| `articles/` | [Why you need a 4-tier ontology](articles/why-you-need-4-tier-ontology.md) |
| `docs/plans/` | [plan, contracts and course outline](docs/plans/001-four-tier-demo.md) |
| `docs/class/` | lessons (empty for now) |
| `ontology/` | tiers 1-3 in Turtle |
| `data/` | tier 4 instances: hotel, smart building, network |
| `queries/` | SPARQL queries |
| `shapes/` | rules R1-R4 as SHACL shapes |
| `events/`, `schemas/` | event files and export schema (empty for now) |
| `src/ontology4tier/` | Python package |
| `tests/` | suites by tier |
| `output/` | generated files, not tracked |

## Quickstart

Needs [uv](https://docs.astral.sh/uv/).

```bash
scripts/verify.sh --quick   # lint, smoke, unit
scripts/verify.sh           # everything
uv run o4t check --at 2026-11-25T12:00:00Z   # check the rules during the stay
```

`o4t check` exits `0` when the data was checked and is clean, `1` on rule violations and `2` when the
check could not be made (bad input, a time without a timezone, a reference to something undescribed).
`--data DIR` checks another directory of instance files against the same ontology.

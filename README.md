# 4-tier ontology demo

Course material for a class on ontologies: a hotel, smart-building and network-security model in
four tiers (BFO, middle, domain, instances). The result will be viewable in
`ontology-graph-visualizer`, a separate repository.

**Status:** tiers 1-4, the loader, guest-record merging and the `who_can_open` query exist (plan
Tasks 1-2). No rules, events, command line or export yet.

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
| `shapes/`, `events/`, `schemas/` | rules and inputs (empty for now) |
| `src/ontology4tier/` | Python package |
| `tests/` | suites by tier |
| `output/` | generated files, not tracked |

## Quickstart

Needs [uv](https://docs.astral.sh/uv/).

```bash
scripts/verify.sh --quick   # lint, smoke, unit
scripts/verify.sh           # everything
```

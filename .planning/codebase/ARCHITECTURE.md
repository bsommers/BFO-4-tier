---
last_mapped_commit: 8fc789b639e106d31e09abf6fe0a5d8b5d2447ad
last_mapped_at: 2026-12-13
---
<!-- refreshed: 2026-12-13 -->

# Architecture

**Analysis Date:** 2026-12-13

## System Overview

```text
┌──────────────────────────────────────────────────────────────────────┐
│ Tier 1  BFO subset        `ontology/tier1-bfo.ttl`                   │
├──────────────────────────────────────────────────────────────────────┤
│ Tier 2  Middle tier       `ontology/tier2-middle.ttl`                │
├──────────────────┬───────────────────────────┬───────────────────────┤
│ Tier 3 hospitality│ Tier 3 IoT / security    │ Tier 3 vocabulary     │
│ `ontology/        │ `ontology/               │ `ontology/            │
│  tier3-hospitality│  tier3-iot-security.ttl` │  tier3-vocabulary.ttl`│
│  .ttl`            │                          │                       │
├──────────────────┴───────────────────────────┴───────────────────────┤
│ Tier 4  Instances         `data/*.ttl`  (one stay, one building)      │
└───────────────┬──────────────────────────────────────────────────────┘
                │ merged by `load()` in `src/ontology4tier/loader.py`
                ▼
┌──────────────────────────────────────────────────────────────────────┐
│ Reasoning / evaluation (in-process, rdflib + pyshacl)                 │
│  `rules.py` (R1-R4 SHACL)  `access.py` (SPARQL)  `events.py` (write) │
│  `identity.py` (guest merge, used by rules and events)                │
└───────────────┬──────────────────────────────────────────────────────┘
                ▼
┌──────────────────────────────────────────────────────────────────────┐
│ CLI  `src/ontology4tier/cli.py`  (`o4t check`, `o4t apply`)            │
│ Output: stdout findings; `output/state/state.ttl` from `apply`        │
└──────────────────────────────────────────────────────────────────────┘
```

## Component Responsibilities

| Component | Responsibility | File |
|-----------|----------------|------|
| Loader | Parse Turtle files (10 MB cap each), reject bad literals, merge into one graph or fail whole | `src/ontology4tier/loader.py` |
| Identity | Merge guest records that share a loyalty number (names never compared) | `src/ontology4tier/identity.py` |
| Rules | Run SHACL shapes R1-R4 at a given time; map each shape to a rule and a finding | `src/ontology4tier/rules.py` |
| Rule shapes | Declarative R1-R4 constraints; a missing fact is a finding, never a silent pass | `shapes/hotel.shacl.ttl` |
| Access | Compute who may open a room at a time via SPARQL | `src/ontology4tier/access.py`, `queries/who_can_open.rq` |
| Events | Parse check-in/check-out JSON, validate against rules, produce a new graph and Turtle text | `src/ontology4tier/events.py` |
| CLI | Argument parsing, exit-code contract (0 clean/applied, 1 violations, 2 error) | `src/ontology4tier/cli.py` |
| Package entry | Version string only | `src/ontology4tier/__init__.py` |
| Build/verify | Repo-wide lint and test runner | `scripts/verify.sh` |
| Doc/graphics generators | Emit the GitHub Pages landing page and brand/diagram assets | `scripts/make_pages.py`, `scripts/make_brand.py`, `scripts/render-graphics.py` |
| Markdown viewer | Browser bundle for the docs hub (built output under `docs/assets/`) | `site-src/md-viewer.ts`, `site-src/build.mjs` |

## Pattern Overview

**Overall:** Layered ontology model with a thin procedural Python core. Schema, instances, rules and queries are data files; Python code only loads, merges, checks and writes them.

**Key Characteristics:**
- The model is data, not code: classes and properties in `ontology/*.ttl`, constraints in `shapes/hotel.shacl.ttl`, queries in `queries/*.rq`.
- Every run is stateless and reads files fresh; the only write is `apply`, which writes a single `state.ttl` into an output directory.
- Checks take an explicit time (`--at`, timezone required), so results are reproducible for a given data set.
- Fail-closed: any load, literal or rule-engine problem raises an error (exit 2) rather than returning partial results.
- Shape names encode rule IDs (`rules:R1-room-type` -> rule `R1`); `rules.py` derives the rule from the shape IRI.

## Four Ontology Tiers

| Tier | Files | Namespace | Role |
|------|-------|-----------|------|
| 1 (upper) | `ontology/tier1-bfo.ttl` | `obo:BFO_*` (real BFO 2020 IRIs) | Subset of BFO 2020 (ISO/IEC 21838-2) used by the demo; `owl:Ontology` `<https://example.org/o4t/tier1-bfo>` |
| 2 (middle) | `ontology/tier2-middle.ttl` | `https://example.org/o4t/mid#` | Local middle tier (Person, Organization, Facility, Artifact, NetworkNode, IoTDevice, InformationContentEntity, CategoryScheme/Tag); imports tier 1 but is modelled on Common Core Ontologies without importing them |
| 3 (domain) | `ontology/tier3-hospitality.ttl` | `.../o4t/hosp#` | Hotel: GuestRole, Room, Reservation, payment token, ID scan, CheckInEvent; imports tier 2 |
| 3 (domain) | `ontology/tier3-iot-security.ttl` | `.../o4t/iot#` | Smart locks, HVAC, lighting, mobile keys, VLANs and network segmentation; imports tiers 2 and 3-hospitality |
| 3 (domain) | `ontology/tier3-vocabulary.ttl` | `.../o4t/vocab#` | SKOS data-sensitivity concepts; tags only, no rule reads them; imports tier 2 |
| 4 (instances) | `data/hotel-ops.ttl`, `data/smart-building.ttl`, `data/security-network.ttl` | `.../o4t/data#` | One invented stay: rooms, guests, reservations, devices, VLANs, audit record |

`cli.py` loads every `ontology/*.ttl` as the schema and every `data/*.ttl` as instances. Instances are checked against the union of tiers 1-4; `apply` writes back only triples that are not part of the schema.

## Layers

**Schema layer (data):**
- Purpose: Define classes, properties and vocabulary
- Location: `ontology/`
- Contains: Turtle ontology modules with `owl:imports` chains
- Depends on: Nothing in code; imports between tiers
- Used by: `cli.load_model`, `loader.load`, tests in `tests/unit/test_tiers.py` and `tests/unit/test_vocabulary.py`

**Instance layer (data):**
- Purpose: The facts a check is run against
- Location: `data/`
- Contains: One stay's rooms, guests, reservations, keys, devices, VLANs, and audit record
- Depends on: Schema layer
- Used by: `cli.load_model`; `apply` reads these and does not modify them (writes `output/state/state.ttl`)

**Load/merge layer:**
- Purpose: Turn files into one trusted graph
- Location: `src/ontology4tier/loader.py`
- Contains: `load()`, `literal_problem()`, `LoadError`
- Depends on: rdflib
- Used by: `cli.py`, `rules.py` (via `literal_problem`), `events.py` (indirectly via `cli`)

**Identity layer:**
- Purpose: Collapse duplicate guest records by loyalty number
- Location: `src/ontology4tier/identity.py`
- Contains: `canonical()` (union-find over `hosp:loyaltyNumber`), `merge_guests()`
- Depends on: rdflib
- Used by: `rules.check()` (merged facts used for checking), `events.apply()` (via `canonical`)

**Rule/query layer:**
- Purpose: Decide whether facts at a time are valid, and who may open what
- Location: `src/ontology4tier/rules.py`, `src/ontology4tier/access.py`, `shapes/hotel.shacl.ttl`, `queries/who_can_open.rq`
- Contains: `check(graph, at) -> list[Finding]`; `who_can_open(graph, room, at) -> list[Grant]`
- Depends on: pyshacl (rules), rdflib SPARQL (access), identity layer
- Used by: `cli.run_check`, `events.apply`, tests

**Event/write layer:**
- Purpose: Apply check-in and check-out events to a copy of the graph
- Location: `src/ontology4tier/events.py`
- Contains: `read_event()`, `parse_event()`, `apply()`, `to_turtle()`, `RuleViolation`; private `_check_in`, `_check_out`, `_accept`, `_vlan`, `_log`
- Depends on: `identity`, `rules`, rdflib
- Used by: `cli.run_apply`

**Presentation layer:**
- Purpose: Human-readable findings; exit-code contract
- Location: `src/ontology4tier/cli.py`
- Contains: `main()`, `run_check()`, `run_apply()`, `report()`, `parse_time()`
- Depends on: all of the above
- Used by: The `o4t` console script (`[project.scripts]` in `pyproject.toml`) and `python -m`-style invocation via `if __name__ == "__main__"`

## Data Flow

### Primary Request Path: `o4t check --at <time>`

1. Parse and require timezone on `--at` (`src/ontology4tier/cli.py:parse_time`)
2. Load schema plus instances into one graph; fail whole on any bad file (`cli.py:load_model` -> `loader.py:load`)
3. Reject bad literals and missing rooms; merge guest records (`rules.py:check` -> `identity.py:merge_guests`)
4. Inject the check time as the single triple `urn:o4t:check urn:o4t:at` and run SHACL shapes with `inference="none"` (`rules.py:check`, `shapes/hotel.shacl.ttl`)
5. Map each failing shape to `R<n>` and sort findings; `cli.report` prints `RULE focus: message` (`cli.py:report`)

### Apply Path: `o4t apply <event.json>`

1. Read and validate the event JSON against field whitelists and name patterns (`events.py:read_event`, `parse_event`, `FIELDS`, `NAME`)
2. Refuse if the output directory holds other `*.ttl` files (`cli.py:run_apply`)
3. Build the new graph with side effects; raise `RuleViolation` if rules fail (`events.py:apply`, `_check_in`, `_check_out`)
4. Write only non-schema triples to `<out>/state.ttl.tmp`, then `os.replace` to `state.ttl` (`cli.py:run_apply`)

### Access Query Flow

1. Caller passes graph, room IRI and time to `access.who_can_open`
2. Verifies the room exists and time has a timezone (`access.py`)
3. Runs `queries/who_can_open.rq` with bindings `?room` and `?at` (`access.py`)

**State Management:**
- No long-lived state in process. Persistent state is the `output/state/state.ttl` file written by `apply`; inputs in `data/` are never changed.

## Key Abstractions

**Finding:**
- Purpose: One rule violation (`rule`, `focus` node, `message`)
- Examples: `src/ontology4tier/rules.py`
- Pattern: `NamedTuple`

**Event:**
- Purpose: Validated check-in or check-out request
- Examples: `src/ontology4tier/events.py`, `events/check-in-8841.json`, `events/check-out-8841.json`
- Pattern: `NamedTuple` built by `parse_event` from a whitelisted JSON object

**Grant:**
- Purpose: One guest/key/lock entitlement from the access query
- Examples: `src/ontology4tier/access.py`
- Pattern: `NamedTuple`

**Shapes as rules:**
- Purpose: Each rule R1-R4 is a set of SHACL shapes whose names start with the rule ID
- Examples: `shapes/hotel.shacl.ttl`
- Pattern: `sh:NodeShape` with `sh:targetClass` / `sh:targetSubjectsOf`; SPARQL constraints read the injected clock triple

## Entry Points

**`o4t` console script:**
- Location: `src/ontology4tier/cli.py:main` (registered in `pyproject.toml` `[project.scripts]`)
- Triggers: `uv run o4t check ...` / `uv run o4t apply ...`
- Responsibilities: Argument parsing, exit codes 0/1/2, error message on stderr for exit 2

**Module execution:**
- Location: `src/ontology4tier/cli.py` (`if __name__ == "__main__"`)
- Triggers: `python -m ontology4tier.cli`
- Responsibilities: Same as the console script

**Tests:**
- Location: `tests/` (`unit`, `integration`, `system`, `smoke`, `torture`, `perf`, `stress`, `security` tiers)
- Triggers: `scripts/verify.sh` or `pytest`
- Responsibilities: Exercise loader, rules, access, events, CLI, and generators

**Doc and asset generators (not runtime):**
- Location: `scripts/make_pages.py`, `scripts/make_brand.py`, `scripts/render-graphics.py`, `scripts/capture-visualizer.mjs`
- Triggers: Run manually
- Responsibilities: Regenerate `docs/index.html`, logo and icon SVG/PNG, diagrams and README screenshots

## Architectural Constraints

- **Threading:** Single-threaded, synchronous Python. No async or worker threads.
- **Global state:** Module-level path constants only (`ROOT` in `cli.py`; `SHAPES` in `rules.py`; `QUERY` in `access.py`; `OWN_NAMESPACES` and `MAX_BYTES` in `loader.py`). No mutable global graph.
- **Circular imports:** None detected. Import direction is `cli -> events -> rules -> identity/loader`; `access` imports only rdflib.
- **Size limits:** Ontology/instance file cap 10 MB (`loader.py:MAX_BYTES`); event JSON cap 64 KB (`events.py:MAX_BYTES`).
- **Time:** All times must carry a timezone; naive datetimes are rejected at CLI, rule and access boundaries.
- **Schema/instance boundary:** `apply` writes only triples that are not in the schema graph, so schema files stay authoritative.

## Anti-Patterns

### Hand-editing the output state file

**What happens:** `output/state/state.ttl` is a generated artifact, rewritten wholesale by `o4t apply`.
**Why it's wrong:** Manual edits are lost on the next apply and bypass rule checks.
**Do this instead:** Change `data/*.ttl` or send an event through `o4t apply` (`src/ontology4tier/events.py`).

### Encoding rule logic in Python

**What happens:** Rule decisions belong in `shapes/hotel.shacl.ttl`; `rules.py` only runs the engine and maps results.
**Why it's wrong:** Rules become invisible to the model and untestable as data.
**Do this instead:** Add or change a `rules:R<n>-*` shape; keep `rules.py` to plumbing (see `rules.py:check`).

### Bypassing the loader

**What happens:** Reading Turtle with `Graph().parse` directly skips the size cap and literal checks.
**Why it's wrong:** Ill-typed or zone-less times would be silently mis-compared.
**Do this instead:** Go through `src/ontology4tier/loader.py:load`.

## Error Handling

**Strategy:** Fail closed with typed errors; the CLI converts every exception to exit 2.

**Patterns:**
- `LoadError(ValueError)` for file/literal problems (`loader.py`)
- `ValueError` for bad time, missing rooms, unknown room (`rules.py`, `access.py`, `cli.py`)
- `RuleViolation` carries findings and refuses an event without writing (`events.py`)
- `cli.main` catches `Exception`, prints `error: ...` to stderr, returns 2 (`cli.py`)

## Cross-Cutting Concerns

**Logging:** `print` to stdout for findings; `print` to stderr for errors. No logging framework.
**Validation:** Three layers: loader literal checks, SHACL shapes for rule validity, event field/name whitelists in `events.py`.
**Authentication:** Not applicable; the demo has no users or sessions. Identity is only loyalty-number merge (`identity.py`).

---

*Architecture analysis: 2026-12-13*

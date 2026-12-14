# Context

Status: Plan 001 Tasks 1-4 are done, Tasks 5-7 remain.
- source: CHANGELOG.md; .planning/scope-brief.md

Quoted text below is as written in each source. Where the scope brief (precedence 0) differs from
Plan 001 (precedence 1), the brief wins; see `../INGEST-CONFLICTS.md`.

## Plan 001: sources and goal
- source: docs/plans/001-four-tier-demo.md

    Replaces the earlier software-factory version. Sources:
    - [`spec/`](../../spec/You-said-Help-me-draft-a-quick-article-on-4-tier-o.md): the 4-tier argument.
    - `ontology-graph-visualizer` (separate repo), pinned at `76f39d7` on `main`: the demo domains, in
      `spec/hospitality-ontology-build-spec.md` and `src/ingest/hospitalitySample.ts`.

    ## 1. Goal

    Course material for a class on ontologies: a hotel model in four tiers that students read,
    query, break and fix, then view in the visualizer. A second article is written from it.

    Assumed until confirmed: students know basic Python and git but not RDF; 7 lessons.

## Plan 001: motivation
- source: docs/plans/001-four-tier-demo.md

    No measurements exist. Success is each lesson's exercise and the test matrix below.

## Plan 001: how the two repos connect
- source: docs/plans/001-four-tier-demo.md

    ```
    this repo                                      ontology-graph-visualizer (own repo)
    ontology/*.ttl -> rules, queries
                  \-> o4t export -> output/hotel-4tier.json  ->  load in the UI
    ```

    - This repo owns the model. The visualizer only displays it. No submodule, no vendored code,
      and no change to the visualizer is needed.
    - The only contract is the visualizer's JSON scene document, `schemaVersion` `1.0.0` (4.4).
    - The visualizer's built-in sample stays as it is. Students compare it with the corrected model.

## Plan 001: model files and tiers
- source: docs/plans/001-four-tier-demo.md

    ### 4.1 Model files (Turtle, hand-written)

    | File | Tier | Visualizer `graphId` |
    |---|---|---|
    | `ontology/tier1-bfo.ttl` | 1 | `bfo-core` |
    | `ontology/tier2-middle.ttl` | 2 | `cco-bridge` |
    | `ontology/tier3-hospitality.ttl` | 3 | `hosp-domain` |
    | `ontology/tier3-iot-security.ttl` | 3 | `iot-sec-domain` |
    | `ontology/tier3-vocabulary.ttl` | 3 | `vocabulary` |
    | `data/hotel-ops.ttl` | 4 | `hotel-ops` |
    | `data/smart-building.ttl` | 4 | `smart-building-iot` |
    | `data/security-network.ttl` | 4 | `security-network` |

    A file imports only its own tier or a lower-numbered one. Links between domain graphs go
    through declared properties. Namespaces are under `https://example.org/o4t/`; Tier 1 uses
    the real BFO 2020 IRIs. Tier 2 is a local middle tier that records `skos:closeMatch` to CCO
    where a matching CCO term has been checked against a pinned CCO release.

## Plan 001: model content and corrections
- source: docs/plans/001-four-tier-demo.md

    Classes follow the visualizer sample. These points change, and each is a class exercise:

    | Visualizer sample / its spec | Corrected model | Lesson point |
    |---|---|---|
    | `InformationContentEntity` in the BFO tier | Tier 2 | It comes from CCO/IAO, not BFO. |
    | `cco:IoTDevice`, `cco:AuditLog` and others in the CCO namespace | Local namespace | Do not mint terms in someone else's namespace. |
    | `Guest` is a subclass of `Person` | `GuestRole` borne by a Person | Kinds versus roles. |
    | `GuestVLAN` under `NetworkNode` under `Artifact` (material) | Information content entity | A VLAN is configuration, not hardware. |
    | SHACL shapes as a subclass of `AccessControlPolicy` | Shapes are not classes | A constraint is not a kind of thing. |
    | `MobileKey` has no link to a reservation | `forReservation` | A rule needs the facts it tests. |
    | `isolatedFrom` asserted | Also no `routesTo` path | A stated claim is not a checked fact. |

## Plan 001: rules, events and queries
- source: docs/plans/001-four-tier-demo.md

    - `load(paths) -> rdflib.Graph`; raises `LoadError(file, reason)`, never returns part of a graph.
    - `check(graph, at: datetime) -> list[Finding(rule, focus, message)]`, sorted. Rules live in
      `shapes/hotel.shacl.ttl`:
      - R1: a room has exactly one status, one of `Available`, `Occupied`, `Dirty`, `OutOfOrder` (so never both `Occupied` and `OutOfOrder`).
      - R2: a key active at `at` needs a reservation covering `at`, a completed check-in, no
        check-out yet, the same guest, and a lock on the reserved room.
      - R3: a guest VLAN is isolated from every restricted VLAN and has no `routesTo` path to one.
      - R4: after check-out, no temporary payment token or ID scan remains.
    - `apply(graph, event) -> graph` for `check_in` and `check_out`: returns a new graph with the
      side effects in the visualizer spec (room status, key, thermostat, lighting, VLAN, audit
      entry, purge), or raises `RuleViolation(findings)` and leaves the input unchanged.
      Events are JSON files; there is no web service.
    - `who_can_open(graph, room, at) -> list[Grant(guest, key, lock)]`, a SPARQL query.
    - Intervals are half-open `[start, end)`, timezone-aware, in UTC.
    - Guest records from the PMS, a booking site and a spa app merge only on a declared shared
      identifier (loyalty number), never on name.
    - CLI: `o4t check --at T | apply EVENT.json | who-can-open ROOM --at T | export`.
      `check` and `apply` exit `0` clean, `1` violations, `2` error (bad input, naive time,
      unknown room or reservation). An incomplete check never exits `0`.

## Plan 001: export contract
- source: docs/plans/001-four-tier-demo.md

    `to_scene(graph) -> dict` with `schemaVersion`, `id`, `title`, `graphs`, `nodes`, `edges`.
    - Nodes are classes, instances, events (`kind: "event"`) and shapes (`kind: "shape"`, text in
      `constraints`, `sh:targetClass` edge). `tier` and `graphId` come from the defining file.
    - `id` matches the sample's style (`hosp:Room`, `Room_204`); `uri` holds the full IRI.
    - Literal values go to `properties` (string, number, boolean or list of strings). Links between
      nodes become edges with `predicate` as a prefixed name.
    - Output is sorted and byte-identical between runs, within 10 MiB, 10,000 nodes, 40,000 edges.

    `schemas/scene-1.0.0.schema.json` records the format so tests run without the visualizer.
    If `OGV_DIR` points at a checkout, one extra test also validates with its `parseJsonIr`
    (skipped, and reported as skipped, otherwise). This was tried against the built-in sample:
    it runs from outside that repo using its installed Vite.

## Plan 001: global constraints
- source: docs/plans/001-four-tier-demo.md

    - Runtime dependencies are only `rdflib` and `pyshacl`. No server, Docker or network needed.
    - Never write into the visualizer's checkout.
    - All people, rooms and addresses are invented.
    - `scripts/verify.sh` passes at the end of every task.

## Plan 001: test matrix
- source: docs/plans/001-four-tier-demo.md

    | ID | Scenario | Expected | Tier |
    |---|---|---|---|
    | T01 | Every class and instance climbs to a BFO class | Holds | unit |
    | T02 | Lower tier refers to a higher one; continuant is also occurrent | Test fails | unit |
    | T03 | Seed data, `check` during the stay | No findings | integration |
    | T04 | One broken fixture per rule R1-R4 | Exactly that finding | integration |
    | T05 | `at` at check-in, at check-out, a second before each | Half-open behavior | unit |
    | T06 | Check-in on the `OutOfOrder` Room 206 | `RuleViolation`, graph unchanged | integration |
    | T07 | Check-in then check-out; same event twice | Key inactive, data purged; replay is a no-op | system |
    | T08 | Indirect `routesTo` path from guest to POS VLAN | R3 finding | unit |
    | T09 | Three guest records, one loyalty number; same name, different numbers | Merged; kept apart | unit |
    | T10 | Truncated file, unknown reference, naive time | Exit 2 | torture |
    | T11 | Quotes, Turtle and SPARQL syntax in names and events | Literal or rejected | unit |
    | T12 | Export twice, shuffled load order | Identical bytes, matches schema | integration |
    | T13 | Export through the visualizer loader | Valid | system |
    | T14 | 5,000 instances | Check and export under 30 s | stress |
    | T15 | Each lesson's exercise on its start state, then its solution | Fails, then passes | system |

## Plan 001: tasks
- source: docs/plans/001-four-tier-demo.md

    Each starts with its failing tests and ends with `scripts/verify.sh` passing.

    1. **Tiers 1-3.** Ontology files, loader, `uv.lock`. T01, T02.
    2. **Tier 4 data and identity.** Data files, record matching, SPARQL `who_can_open`. T05, T09.
    3. **Rules.** Shapes, `check`, CLI. T03, T04, T08, T10.
    4. **Events.** `apply`, event files. T06, T07, T11.
    5. **Export.** `export.py`, JSON Schema, conformance test. T12, T13, T14. Load the result in the
       visualizer and look at it.
    6. **Lessons.** `docs/class/NN-*.md`, exercises, solutions. T15.
    7. **Article 2.** `articles/why-four-tiers-in-a-hotel.md`, with screenshots from Task 5.

## Plan 001: course outline
- source: docs/plans/001-four-tier-demo.md

    | # | Lesson | Exercise | Needs task |
    |---|---|---|---|
    | 1 | Why four tiers (article 1) | Sort hotel terms into tiers in the visualizer | none |
    | 2 | BFO: continuants, occurrents, roles | Fix `Guest` as a subclass of `Person` | 1 |
    | 3 | Middle and domain tiers | Fix the VLAN and namespace mistakes | 1 |
    | 4 | Instances, identity, SPARQL | Merge the guest records; who can open Room 204? | 2 |
    | 5 | Rules: OWL open world versus SHACL checks | Find the route that breaks VLAN isolation | 3 |
    | 6 | Events and time | A key still works after check-out: find out why | 4 |
    | 7 | Integration | Export, view, and add a spa domain without editing Tiers 1-2 | 5 |

## Plan 001: article 2 outline
- source: docs/plans/001-four-tier-demo.md

    "Four tiers in a hotel": a guest checks in, and one event touches the property system, door
    lock, thermostat and network. Follow `MobileKey_441` up to BFO; show one modelling mistake
    and its fix; show a rule catching a stale key; show what adding the spa domain changes.
    Claims are limited to what the demo actually does.

## Plan 001: risks
- source: docs/plans/001-four-tier-demo.md

    | Risk | Mitigation |
    |---|---|
    | Visualizer format changes | Pinned commit; conformance test when bumping it. |
    | Upper-ontology modelling disputes | Each correction states its reason; present it as a choice. |
    | `check` passes because facts are missing | Required-property shapes; exit 2 on unknown references. |

## Plan 001: verification
- source: docs/plans/001-four-tier-demo.md

    ```bash
    scripts/verify.sh --quick
    scripts/verify.sh
    OGV_DIR=<visualizer checkout> scripts/verify.sh   # from Task 5, includes the conformance test
    ```

## Proposed stages (not yet approved)
- source: .planning/scope-brief.md

    1. Foundations: namespaces, module layout.
    2. Interoperability.
    3. Domains.
    4. Integration and graph database.
    5. Course, book, articles.

## Open questions
- source: .planning/scope-brief.md

    - Audience.
    - Namespace IRI.
    - Graph database choice.

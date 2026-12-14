# BFO-4-tier

## What This Is

A Python command-line tool (`o4t`) and a four-tier ontology (BFO upper, middle, domain, instance),
used as course material on ontologies. It began as a one-hotel demo that students read, query,
break and fix. It is growing into more domains, exchange with other tools and a graph database,
with a course, articles and a book built on the same material.

## Core Value

Students can learn it: a new learner completes the course exercises and extends the ontology to a
new domain.

This is also the success metric. No measurements exist yet.

## Requirements

### Validated

- ✓ Four-tier model of one hotel stay (BFO subset, middle tier, hospitality and IoT/security domains, invented instances) — 0.1.0
- ✓ Loader that rejects a bad file whole — 0.1.0
- ✓ Guest records merged on loyalty number, never on name — 0.1.0
- ✓ `who_can_open` SPARQL query (Python only, no command yet) — 0.1.0
- ✓ Rules R1-R4 as SHACL shapes, and `o4t check` — 0.1.0
- ✓ `o4t apply` for check-in and check-out events (Plan 001 Task 4) — unreleased
- ✓ SKOS data-sensitivity tags — unreleased
- ✓ Articles, documentation and GitHub Pages site — 0.1.0 and unreleased

### Active

Detail and IDs are in `REQUIREMENTS.md`.

- [ ] Finish Plan 001: export, `who-can-open`, 7 lessons, article 2
- [ ] Domains as self-contained modules: software development, product management (including AI product management), IoT, cybersecurity, AI (hospitality exists)
- [ ] Open interoperability: W3C standards, SHACL, Protégé and other tools
- [ ] Live integration with the ontology visualizer and other ontology exchange tools
- [ ] Graph database integration
- [ ] A full ontology course, Substack articles and a book

### Out of Scope

- Book manuscript in this repository — the repository is public.
- Real personal or booking data — all people, rooms and addresses are invented.
- The original spec's software-factory design (LinkML compile pipeline, bridge predicates, CI/CD
  policy gate, `urn:enterprise` identifiers) — replaced by Plan 001. It may serve as input for later
  domains, but no source says so.

## Context

- Stack: Python 3.12+, `uv`, `rdflib`, `pyshacl`; Turtle, SHACL and SPARQL. Runs from a source checkout only.
- Sources, highest precedence first: `scope-brief.md` (owner, 2026-12-13), `docs/plans/001-four-tier-demo.md`
  (Plan 001), `spec/` (chat export, medium confidence). Ingest detail is in `intel/` and `INGEST-CONFLICTS.md`.
- Plan 001 Tasks 1-4 are done. Tasks 5-7 (export, lessons, article 2) remain.
- Companion viewer: `ontology-graph-visualizer`, a separate repository. Plan 001 pins it at `76f39d7`.
- Known issues (detail in `codebase/CONCERNS.md`):
  - The placeholder namespace is hard-coded across model, code and tests.
  - Rules and events are hotel-specific, and `check` refuses a graph with no hotel room.
  - A standard SHACL validator silently passes some rules, because `o4t` injects the check time.
  - `who_can_open` does not merge guest records, while `check` does.
  - `apply` writes a state file that the next run does not read unless `--data` points to it.
  - The performance and stress test tiers are empty.

## Constraints

- **Runtime**: Python command-line tool — owner-supplied.
- **Audience (provisional)**: students know basic Python and git but not RDF; 7 lessons — assumed by Plan 001, unconfirmed.
- **Dependencies (Plan 001 work)**: only `rdflib` and `pyshacl`; no server, Docker or network.
- **Visualizer (Plan 001 work)**: the only contract is its JSON scene document, `schemaVersion` `1.0.0`; never write into its checkout.
- **Modelling**: a file imports only its own tier or a lower one; do not mint terms in another project's namespace.
- **Data**: invented only.
- **Repository**: public, including `.planning/`. No machine names or local absolute paths in tracked files; the book manuscript stays out.
- **Verification**: `scripts/verify.sh` passes at the end of every task.

Whether the two "Plan 001 work" limits also bind later stages is not decided (see Open Questions).

## Key Decisions

There are no ADRs, so no decision is locked.

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Hotel, smart building and network security replace the software-factory demo | Plan 001 | — Pending |
| Hand-written Turtle, not LinkML | Plan 001 section 4.1; students read the files directly | — Pending |
| Local middle tier and namespaces, with `skos:closeMatch` to checked CCO terms | Plan 001; no terms minted in another namespace (no matches recorded yet) | — Pending |
| This repository owns the model; the visualizer only displays it | Plan 001 section 3 | — Pending |
| New work is designed so domains, course, articles and book can reuse it | Owner, scope brief | — Pending |
| `.planning/` is tracked in git | Owner | — Pending |

## Open Questions

Owner decisions needed. Each is tagged with the phase that needs the answer.

| Question | Needed by |
|----------|-----------|
| Who is the audience? (Plan 001's assumption stands for Phase 1) | Phase 6 |
| What is the namespace IRI? (now `https://example.org/o4t/`) | Phase 3 |
| Which graph database? | Phase 5 |
| Do Plan 001's dependency and visualizer limits bind later stages? | Phase 2 (dependencies), Phase 5 (visualizer) |
| Should `who_can_open` merge guest records as `check` does? | Phase 1 |
| Which domain comes first after hospitality? (roadmap proposes software development) | Phase 2 |
| What counts as done for the Substack articles and the book? | Phase 6 |

The stages proposed in the scope brief are not owner-approved. The roadmap uses them as input only.

## Evolution

This document changes at phase transitions and milestone boundaries.

**After each phase:**
1. Move invalidated requirements to Out of Scope, with the reason.
2. Move shipped requirements to Validated, with the phase.
3. Add new requirements to Active.
4. Log decisions in Key Decisions and remove answered Open Questions.
5. Correct "What This Is" if it has drifted.

**After each milestone:**
1. Review every section.
2. Check that the Core Value is still the right priority.
3. Check that the Out of Scope reasons still hold.
4. Update Context with the current state.

---
*Last updated: 2026-12-14 after initial ingest*

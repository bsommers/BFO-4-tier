# Synthesis

Mode: new. Precedence (lower wins): scope brief 0, Plan 001 1, spec 2.

## Documents (3)

- PRD 1: `.planning/scope-brief.md`
- DOC 1: `docs/plans/001-four-tier-demo.md`
- SPEC 1: `spec/You-said-Help-me-draft-a-quick-article-on-4-tier-o.md` (chat export, medium confidence; its article portion is not extracted separately)
- ADR 0, UNKNOWN 0

## Status of existing work

- Plan 001 Tasks 1-4 are done (CHANGELOG.md). Tasks 5-7 remain and are folded into the GSD roadmap.

## Intel

- `decisions.md`: 0 decisions, 0 locked.
- `requirements.md`: 11 requirements.
  - Goals: REQ-reusable-design, REQ-more-domains, REQ-tool-integration, REQ-graph-database, REQ-open-interoperability, REQ-ontology-course, REQ-substack-articles, REQ-book
  - Plan 001 remaining: REQ-scene-export (Task 5), REQ-class-lessons (Task 6), REQ-hotel-article (Task 7)
  - Acceptance criteria are absent for all goals except REQ-book (manuscript stays out of the public repository).
- `constraints.md`: 12 constraints (schema 6, nfr 3, protocol 2, api-contract 1). Most are marked overridden or not adopted; read the marker before using one.
- `context.md`: 16 topics. Plan 001 contracts, constraints, tests and tasks are here; they govern Tasks 5-7.

## Proposed stages (not yet approved by the owner)

1. Foundations: namespaces, module layout.
2. Interoperability.
3. Domains.
4. Integration and graph database.
5. Course, book, articles.

The brief does not say where Plan 001 Tasks 5-7 fall in these stages.

## Open questions

- Audience.
- Namespace IRI.
- Graph database choice.
- Whether Plan 001's dependency and visualizer limits bind the new stages (not stated by any source).

## Conflicts

0 blockers, 0 competing variants, 8 auto-resolved (plus 1 informational note). Detail: `../INGEST-CONFLICTS.md`.

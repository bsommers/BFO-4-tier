---
gsd_state_version: "1.0"
current_phase: 01
current_phase_name: Finish the Class Demo
status: verifying
stopped_at: Completed 01-10-PLAN.md
last_updated: "2026-12-16T04:47:31.253Z"
last_activity: 2026-12-15
last_activity_desc: Phase 01 execution started
state_head: 7b7298a44c1bf90a83e770b6a9b431278a765d5b
progress:
  total_phases: 6
  completed_phases: 0
  total_plans: 10
  completed_plans: 10
  percent: 0
---

# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-12-14)

**Core value:** A new learner completes the course exercises and extends the ontology to a new domain.
**Current focus:** Phase 01 — Finish the Class Demo

## Current Position

Phase: 01 (Finish the Class Demo) — EXECUTING
Plan: 10 of 10
Status: Phase complete — ready for verification
Last activity: 2026-12-15 — Phase 01 execution started

Progress: [░░░░░░░░░░] 0%

## Performance Metrics

**Velocity:**
- Total plans completed: 0
- Average duration: -
- Total execution time: -

**By Phase:**

| Phase | Plans | Total | Avg/Plan |
|-------|-------|-------|----------|
| - | - | - | - |

**Recent Trend:**
- Last 5 plans: -
- Trend: -

**Per-Plan Metrics:**

| Plan | Duration | Tasks | Files |
|------|----------|-------|-------|
| Phase 01 P01 | 1 session | 3 tasks | 9 files |
| Phase 01 P02 | 20min | 2 tasks | 3 files |
| Phase 01 P03 | 25min | 2 tasks | 8 files |
| Phase 01 P04 | 25min | 3 tasks | 13 files |
| Phase 01 P05 | 20min | 3 tasks | 13 files |
| Phase 01 P06 | 40min | 3 tasks | 14 files |
| Phase 01 P07 | 1 session | 2 tasks | 12 files |
| Phase 01 P08 | 17min | 2 tasks | 5 files |
| Phase 01 P09 | 12min | 2 tasks | 9 files |
| Phase 01 P10 | 4min | 2 tasks | 5 files |

## Accumulated Context

### Decisions

Decisions are logged in the PROJECT.md Key Decisions table. No ADRs; nothing is locked.

- Plan 001 Tasks 1-4 are done; Tasks 5-7 make up Phase 1.
- Plan 001 governs Phase 1 (only `rdflib` and `pyshacl`; visualizer contract is JSON scene 1.0.0).
- Roadmap assumes standard granularity and sequential phase numbers (config sets neither).
- [Phase 01]: jsonschema is a dev-only dependency (user approved); shape nodes only for NodeShapes with sh:targetClass
- [Phase 01]: Date-times exported with explicit +00:00 offset; export limits read at call time
- [Phase 01]: who_can_open merges guests via merge_guests and reports the issued-to record (01-03)
- [Phase 01]: Commands chain through output/state/state.ttl by default; --fresh ignores it; --overlay ignores it (01-03)
- [Phase 01]: Lesson checkers report loader errors in learner files as AssertionError; a missing work folder fails with the copy command and never reads the main model
- [Phase 01]: Lesson 4 merges guest records by adding the missing loyalty number; the key stays issued to the spa record
- [Phase 01]: Lesson 7 checker asks for the shape of the export (new tier-3 graph, classes reaching tier 1, linked tier-4 instances), never the solution's names
- [Phase 01]: Article spa screenshot selects the spa appointment so the inspector names its links to the guest and reservation (01-08)
- [Phase 01]: Article 2 climbs MobileKey_441 to BFO by script output; the screenshot is described as showing only the Tier 3 and Tier 2 lineage (01-09)
- [Phase 01]: rules.check hands pyshacl a private Graph subclass that caches prepared queries; rdflib and pyshacl are not patched (01-10)

### Pending Todos

None yet.

### Blockers/Concerns

- [Phase 1] `who_can_open` does not merge guest records, unlike `check` (undecided; affects lesson 4).
- [Phase 1] `apply` does not read its earlier state by default (affects lesson 6).
- [Phase 2] Owner to confirm the first new domain and whether the dependency limit still applies.
- [Phase 3] Namespace IRI is open.
- [Phase 5] Graph database choice and the reach of Plan 001's visualizer limits are open.
- [Phase 6] Audience is open.

## Deferred Items

| Category | Item | Status | Deferred At | Milestone |
|----------|------|--------|-------------|-----------|
| *(none)* | | | | |

## Session Continuity

Last session: 2026-12-16T04:47:31.233Z
Stopped at: Completed 01-10-PLAN.md
Resume file: None

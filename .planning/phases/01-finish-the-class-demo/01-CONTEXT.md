# Phase 1: Finish the Class Demo - Context

**Gathered:** 2026-12-14
**Status:** Ready for planning

<domain>
## Phase Boundary

Finish Plan 001: `o4t export` (scene JSON 1.0.0), the `o4t who-can-open` command, 7 lessons with
exercises and solutions, and the article "Why four tiers in a hotel".

</domain>

<decisions>
## Implementation Decisions

### Lesson format
- **D-01:** Each lesson is checked by its own named pytest, which fails on the start state and passes after the solution (same mechanism as T15).
- **D-02:** Each lesson has its own start and solution folders of model files. The main model stays correct; students work on a copy; no lesson branches.
- **D-03:** Lesson 1 uses an answer file (tier per term, filled in while looking at the visualizer) checked by a test.
- **D-04:** Lessons are self-study: concept, worked example, exercise, hint and explanation of the answer.

### Guest merging
- **D-05:** `who_can_open` merges guest records by loyalty number the same way `check` does. Lesson 4 teaches merging through its own start state, not through a gap in the released code.

### State and stale key
- **D-06:** If a state file exists, `apply` and `check` continue from it by default; a reset option returns to the seed data. `who-can-open` should follow the same default.
- **D-07:** `data/` stays a stay in progress, with a comment saying so. Lesson 6's start folder supplies the check-out that leaves a key active.

### Audience and scope
- **D-08:** Students know basic Python and git, not RDF. Lessons teach RDF, Turtle, SPARQL and SHACL from zero.
- **D-09:** Keep the 7 lessons of Plan 001 section 8; no setup lesson.
- **D-10:** Build a small spa domain as lesson 7's solution; article 2 shows what it changes, without editing Tiers 1-2.

### Claude's Discretion
- Export details, including `tier` and `graphId` for files not listed in Plan 001 section 4.1 (such as a learner's spa file).
- Folder names, reset option name, answer-file format.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Contracts, tests and course outline
- `docs/plans/001-four-tier-demo.md` — governs this phase: contracts (4), constraints (5), test matrix T12-T15 (6), tasks 5-7 (7), lessons (8), article outline (9)
- `.planning/ROADMAP.md` — Phase 1 success criteria and planning notes
- `.planning/REQUIREMENTS.md` — EXP-01..03, CLI-01, CRS-01, PUB-01
- `articles/why-you-need-4-tier-ontology.md` — source for lesson 1; do not edit unasked

### Known problems
- `.planning/codebase/CONCERNS.md` — state chaining, identity mismatch, silent SHACL passes, empty stress tier

### Visualizer
- Separate `ontology-graph-visualizer` repository pinned at `76f39d7`; never write into its checkout (Plan 001 sections 3 and 4.4)

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `src/ontology4tier/identity.py` `merge_guests`: use it for D-05.
- `src/ontology4tier/cli.py` `load_model`, `run_apply`: state file is `output/state/state.ttl`; D-06 changes the `--data` default.
- `src/ontology4tier/access.py` `who_can_open` and `queries/who_can_open.rq`: behind the new command.

### Established Patterns
- Exit codes: 0 clean, 1 violations, 2 could not be done.
- Only `rdflib` and `pyshacl` at runtime; `scripts/verify.sh` passes after each task.

### Integration Points
- New `export` module and `schemas/scene-1.0.0.schema.json`; lessons under `docs/class/`.
- D-06 changes documented behaviour: update `docs/`, captures and the catalog in `scripts/make_pages.py`; keep tests isolated from a leftover state file.

</code_context>

<specifics>
## Specific Ideas

No specific requirements beyond the decisions above.

</specifics>

<deferred>
## Deferred Ideas

None — discussion stayed within phase scope.

</deferred>

---

*Phase: 1-Finish the Class Demo*
*Context gathered: 2026-12-14*

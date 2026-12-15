---
phase: 01-finish-the-class-demo
plan: 02
subsystem: export
tags: [limits, edge-cases, stress, performance]
requires: ["01-01"]
provides:
  - "export.MAX_NODES, MAX_EDGES, MAX_BYTES (visualizer limits, read at call time)"
  - "tests/unit/test_export.py: 28 edge-behaviour tests"
  - "tests/stress/test_scale.py: T14, 5,004 instances through the CLI under 30 s"
affects: [verify.sh runtime, lesson 1]
status: complete
commits: 2
plan_head_before: ef5ae13d7aa59a7ef92a44a8174854fda21c7a8b
plan_head_after: b19f9ec67505c6bf1cad2140ab160bd3a151277e
actuals:
  tokens: 14000
  tasks: 2
  commits: 2
key-files:
  created:
    - tests/unit/test_export.py
    - tests/stress/test_scale.py
  modified:
    - src/ontology4tier/export.py
key-decisions:
  - "Date-times are written through datetime.isoformat(), so an explicit offset (+00:00) replaces Z"
  - "rules.py left unchanged: T14 passes without it"
requirements-completed: [EXP-01, EXP-02, EXP-03]
---

# Phase 1 Plan 02: Export limits and T14 Summary

The export now refuses documents over the visualizer's limits, writes date-times with an explicit offset, and a 5,004-instance check-plus-export runs in 21.3 s on a 24-core Linux host.

## Tasks

| Task | Result | Commit |
|------|--------|--------|
| 1 Limits and edge behaviour | done, 28 tests | d524047 |
| 2 T14 scale test | done | b19f9ec |

## T14 timings (check plus export, through `main`)

| Machine | Cores | Elapsed |
|---------|-------|---------|
| remote Linux host | 24 | 21.3 s |
| local workstation | 32 | 28.0 s (29.0 s whole pytest stage in verify.sh) |

Local margin is thin (about 7%). Profiling the check (not committed) shows about two thirds of the time in pyparsing: pyshacl re-parses each SPARQL constraint once per focus node (4,448 parses for 556 stays x 8 constraints). Caching the parsed query would remove most of it. The plan allows touching `rules.py` only when the budget is exceeded, so it was not touched; this is the first thing to do if T14 turns flaky. Export alone takes about 1.7 s.

## Verification

- `uv run pytest -q tests/unit/test_export.py`: 28 passed.
- `scripts/verify.sh` with OGV_DIR set (local): PASS 20/20, 41 s.
- Generated data: 556 stays x 9 = 5,004 typed Tier 4 individuals, check prints `no findings`, 5,059 nodes and 11,738 edges (under 10,000 / 40,000).

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Date-times were written with `Z`, not an explicit offset**
- **Found during:** Task 1 (precision test)
- **Issue:** `str(literal)` kept the lexical `...Z`; the plan requires a string ending `+00:00`.
- **Fix:** `json_value` uses `datetime.isoformat()` for zone-aware date-times. Ids and graph ids unchanged.
- **Files modified:** src/ontology4tier/export.py
- **Commit:** d524047

### Interpretation notes

- "Two namespaces declared under one prefix with the same local name: ValueError": the export already gives the second namespace its full IRI as id, so the two nodes stay distinct and nothing merges silently. The test pins that. A real id clash (an IRI in the data namespace whose local part is `hosp:Room`) raises ValueError, also tested.
- A triple whose object is never a subject in the files has no edge (existing 01-01 behaviour); the duplicate-edge test therefore types both ends.

## Pending human verification

None for this plan (the 01-01 browser check is still pending).

## Known Stubs

None.

## Threat Flags

None. T-01-05 mitigated: limits raise before any write, and an existing output file is left unchanged (tested).

## Self-Check: PASSED

tests/unit/test_export.py and tests/stress/test_scale.py exist; commits d524047 and b19f9ec are ancestors of HEAD.

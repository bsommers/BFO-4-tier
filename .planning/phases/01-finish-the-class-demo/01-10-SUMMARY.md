---
phase: 01-finish-the-class-demo
plan: 10
subsystem: rules
tags: [performance, pyshacl, rdflib, sparql, gap-closure]
requires:
  - phase: 01-02
    provides: "the export and the 5,000-instance timing test T14"
  - phase: 01-09
    provides: "the finished class and article"
provides:
  - "rules.check parses each rule query once"
  - "T14 times the installed o4t command in subprocesses"
  - "findings pinned for all nine SPARQL constraints on two stays"
affects: [phase 01 verification]
status: complete
completed: 2026-12-15
commits: 2
plan_head_before: ffd2333459be0ef7152187a23ac05df8cd9789f5
plan_head_after: 7b7298a44c1bf90a83e770b6a9b431278a765d5b
actuals:
  tokens: 2800
  tasks: 2
  commits: 2
tech-stack:
  added: []
  patterns:
    - "a Graph subclass over the same store reuses prepared queries, kept on the instance"
key-files:
  created: []
  modified:
    - src/ontology4tier/rules.py
    - tests/integration/test_rules.py
    - tests/stress/test_scale.py
    - CHANGELOG.md
    - .planning/REQUIREMENTS.md
key-decisions:
  - "rules.check hands pyshacl a private Graph subclass that caches prepared queries by query text; rdflib and pyshacl are not patched"
requirements-completed: [EXP-03]
coverage:
  - id: D1
    description: "Installed check and export of 5,004 instances inside the 30 s budget, at most 15.0 s in three runs"
    requirement: EXP-03
    verification:
      - kind: e2e
        ref: "tests/stress/test_scale.py#test_t14_check_and_export_5000_instances"
        status: pass
    human_judgment: false
  - id: D2
    description: "Each of the nine SPARQL constraints reports the same rule, focus and message with two stays, either one broken"
    requirement: EXP-03
    verification:
      - kind: integration
        ref: "tests/integration/test_rules.py#test_each_sparql_constraint_reports_only_the_broken_stay"
        status: pass
    human_judgment: false
  - id: D3
    description: "One check parses each rule query once"
    verification:
      - kind: integration
        ref: "tests/integration/test_rules.py#test_each_rule_query_is_parsed_once"
        status: pass
    human_judgment: false
---

# Phase 1 Plan 10: EXP-03 Gap Closure Summary

`o4t check` now parses each rule query once, so the installed check plus export of 5,004 instances takes about 7.5 s instead of 35.2 s, with the pinned findings unchanged.

## Tasks

| Task | Result | Commit |
|------|--------|--------|
| 1 Prepared queries, installed-command T14, pinned findings | done | f8f7271 |
| 2 Measure the margin, close EXP-03 | done | 7b7298a |

## Timings

T14, installed `o4t check` then `o4t export`, 5,004 instances, on the development host (32 cores). Load is the 1-minute average printed at the end of each run.

| Run | Time | Load |
|-----|------|------|
| Baseline, unchanged `rules.py` (failed, as expected) | 35.2 s | 10.18 |
| After the change | 7.7 s | 9.74 |
| Tracer gate re-run | 7.5 s | 8.38 |
| Measured run 1 | 7.5 s | 7.94 |
| Measured run 2 | 7.4 s | 7.18 |
| Measured run 3 | 7.5 s | 9.41 |

The target was at most 15.0 s in each measured run. No run was discarded or repeated to get a pass. The load was higher than during planning (2.5 to 3.0); other activity was running on the host.

## Verification

- The findings tests (one clean two-stay graph, and eight breaks on each of the two stays) passed before `rules.py` was edited and pass after it.
- The parse-once test failed before the edit (20 parses for 9 distinct texts) and passes after it.
- `tests/integration/test_rules.py`: 61 passed. The tests that were there before are unchanged.
- `shapes/`, `data/`, `ontology/`, the T14 data, `STAYS` and `BUDGET_SECONDS` are unchanged from fa70029.
- `scripts/verify.sh` with `OGV_DIR` set: PASS 21/21. The visualizer checkout's status did not change.

## Deviations from Plan

- Commits were made directly on `main`, the default branch, as the orchestrator directed for this run and as the earlier plans of this phase did. The config has no `git.allow_default_branch_commits` override and none was added.

## Known Stubs

None.

## Threat Flags

None. No new endpoint, file access or package. The query cache lives on one data graph for one check.

## Pending human verification

The human items in 01-VERIFICATION.md still stand. The 01-REVIEW.md warnings were out of scope.

## Self-Check: PASSED

The modified files exist; commits f8f7271 and 7b7298a are ancestors of HEAD.

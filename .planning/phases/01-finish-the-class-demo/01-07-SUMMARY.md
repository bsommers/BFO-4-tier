---
phase: 01-finish-the-class-demo
plan: 07
subsystem: course
tags: [lessons, pytest, events, time, export, spa-domain, class]
requires: ["01-04"]
provides:
  - "Lesson 6 (events as records, half-open intervals, time zones, R2 and R4) with start and solution folders and a checker"
  - "Lesson 7 (export, view, add a spa domain without editing Tiers 1-2) with comment-only start files, a small invented spa solution and a shape-based checker"
  - "Export graph ids tier3-spa and spa-ops; output/hotel-spa.json"
affects: [plan 01-08, plan 01-09]
status: complete
commits: 2
plan_head_before: 01b2de08ede4f6b8c28d33a6e416718f5885d60e
plan_head_after: 68a3bf002da0d7287890cb9fc3977ff64f7e6430
actuals:
  tokens: 11200
  tasks: 2
  commits: 2
tech-stack:
  added: []
  patterns:
    - "an overlay checker asks for the shape of the exported scene (new tier-3 graph, classes reaching tier 1 over rdfs:subClassOf edges, new tier-4 instances typed by them, an edge into the hotel graphs), never for the solution's names"
    - "a check that a rule passes also asserts the facts the rule reads are still there, so deleting the check-out record or the key does not count as a fix"
key-files:
  created:
    - docs/class/06-events-and-time.md
    - docs/class/07-add-a-domain.md
    - docs/class/test_lesson_06.py
    - docs/class/test_lesson_07.py
    - docs/class/exercises/06/start/data/hotel-ops.ttl
    - docs/class/exercises/06/start/data/smart-building.ttl
    - docs/class/exercises/06/solution/data/hotel-ops.ttl
    - docs/class/exercises/06/solution/data/smart-building.ttl
    - docs/class/exercises/07/start/ontology/tier3-spa.ttl
    - docs/class/exercises/07/start/data/spa-ops.ttl
    - docs/class/exercises/07/solution/ontology/tier3-spa.ttl
    - docs/class/exercises/07/solution/data/spa-ops.ttl
  modified: []
key-decisions:
  - "Lesson 6 start folder has the hand-typed check-out record on top of the stay in progress; the lesson contrasts it with `o4t apply`, and shows `who-can-open` already answering `no one` while the key record says active"
  - "Lesson 7 checker also refuses any overlay file named tier1-/tier2- and any subject in mid: or BFO namespaces, so replacing a lower tier by file name does not pass"
  - "Spa solution avoids every property the rules read, so the existing rules have nothing to say about it"
requirements-completed: []
---

# Phase 1 Plan 07: Lessons 6-7 Summary

Lessons 6 and 7 are written with start and solution folders and checkers that fail on the start state and pass on the solution; lesson 7 takes a learner from export to their own spa domain without touching Tiers 1-2.

## Tasks

| Task | Result | Commit |
|------|--------|--------|
| 1 Lesson 6: a key still works after check-out | done | cd90bd6 |
| 2 Lesson 7: add a spa domain without touching Tiers 1-2 | done | 68a3bf0 |

## Verification

- `scripts/verify.sh` on the remote Linux host (rsync of the working tree): PASS 21/21 in 39 s, run once after both tasks. `ruff check .` clean. Locally `tests/system/test_lessons.py`: 43 passed.
- Lesson 6: `o4t check --at 2026-11-28T00:00:00Z --overlay` on the start folder exits 1 with R2 twice on MobileKey_441 and R4 on the token and the scan; the solution exits 0 with `no findings`. Mutation probes: deleting the check-out record fails, deleting the key fails, leaving the token and scan fails. Applying the real event with `o4t apply ... --out output/lesson-06-applied` gives `no findings` at AFTER.
- Lesson 6 teaching point confirmed: `who-can-open Room_204 --at 2026-11-27T10:45:00Z --overlay output/lesson-06` prints `no one` while the key record is active; on the main data the same command prints Jane's key.
- Lesson 7: start export is 81 nodes and 117 edges and fails with `no new Tier 3 graph`; the solution exports 87 nodes and 127 edges with graphs `tier3-spa` and `spa-ops`, and `grep` finds both in `output/hotel-spa.json`. Probes: a `tier2-middle.ttl` in the overlay fails, a `mid:` subject fails, removing the links to the hotel fails, a class with no superclass fails, a rule finding (an invalid room status) fails, and a prefix and naming variant passes (names are not required).
- Every command and output shown on the two pages was run and pasted from real output. ontology/ and data/ are unchanged by this plan (`git status --porcelain ontology data` is empty).

## Deviations from Plan

None - plan executed as written. The `scripts/verify.sh` step was run once after both tasks, not after each.

## Pending human verification

- Load `output/hotel-spa.json` (made with `uv run o4t export --overlay docs/class/exercises/07/solution --out output/hotel-spa.json`) in the visualizer with the file button in its header, and confirm the spa graphs show in Tiers 3 and 4, linked to the guest and reservation, with no error banner (roadmap criterion 4). Not done: needs a person and a browser.
- Read lessons 6 and 7 as a newcomer with no RDF (D-08). The 01-04 pending items for the visualizer setup also still stand.

## Known Stubs

None.

## Threat Flags

None. The spa data is invented; the page and files hold only repository-relative paths.

## Self-Check: PASSED

Files verified present: all 12 plan files. Commits cd90bd6 and 68a3bf0 are ancestors of HEAD.

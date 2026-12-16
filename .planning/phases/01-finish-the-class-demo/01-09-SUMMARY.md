---
phase: 01-finish-the-class-demo
plan: 09
subsystem: publishing
tags: [article, site, class, readme, pytest]
requires:
  - phase: 01-07
    provides: "seven lessons and the spa solution overlay"
  - phase: 01-08
    provides: "three screenshots under docs/assets/article/"
provides:
  - "articles/why-four-tiers-in-a-hotel.md and its site copy"
  - "class and article linked from README, docs hub, user manual and changelog"
  - "T15 asserts lessons 01-07 are present and linked in order"
affects: [phase 01 verification]
status: complete
completed: 2026-12-15
commits: 2
plan_head_before: f4f814d4aaf8248f6ebd32a6f6fbf4c3d997dbe0
plan_head_after: cf1807a5be05193ddf93739b0da563be2926a4ab
actuals:
  tokens: 7700
  tasks: 2
  commits: 2
tech-stack:
  added: []
  patterns:
    - "each bash block of the article is followed by its exact output, so the pairs can be re-run and compared"
key-files:
  created:
    - articles/why-four-tiers-in-a-hotel.md
    - docs/articles/why-four-tiers-in-a-hotel.md
  modified:
    - scripts/make_pages.py
    - docs/index.html
    - README.md
    - CHANGELOG.md
    - docs/README.md
    - docs/usermanual/README.md
    - tests/system/test_lessons.py
key-decisions:
  - "Article 2 climbs from MobileKey_441 to BFO with a short rdflib script and its output; the screenshot is described as showing only mobile key and authentication token"
requirements-completed: [PUB-01, CRS-01]
coverage:
  - id: D1
    description: "Article 2 on the site, with screenshots from the export and commands that print what it shows"
    requirement: PUB-01
    verification:
      - kind: unit
        ref: "tests/unit/test_pages.py"
        status: pass
    human_judgment: true
    rationale: "Truthfulness of prose is a judgement (roadmap criterion 5)"
  - id: D2
    description: "Seven lessons present, linked in order from the class index, links resolving"
    requirement: CRS-01
    verification:
      - kind: e2e
        ref: "tests/system/test_lessons.py#test_the_class_has_its_seven_lessons_linked_in_order"
        status: pass
    human_judgment: false
---

# Phase 1 Plan 09: Article 2 and Close-out Summary

"Why four tiers in a hotel" is on the site with three screenshots and nine commands shown with their real output, and the seven-lesson class is linked from the project and covered by a completeness test.

## Tasks

| Task | Result | Commit |
|------|--------|--------|
| 1 Article, listed on the site | done | 039dd4c |
| 2 Link the class, completeness test (D-09) | done | cf1807a |

## Verification

- All nine `bash` blocks in the article were run from the repository root and their output matched the `text` block after each one, byte for byte. A later edit changed prose only.
- The before and after table in the article matches a triple diff between `data/` and the state file written by the check-in event.
- "81 and 117 before": the spa export adds 6 nodes and 10 edges and leaves every original node and edge unchanged.
- `tests/system/test_lessons.py` and `tests/unit/test_pages.py`: 48 passed. Hiding lesson 4's checker, and then lesson 7's page, makes the new test fail.
- `scripts/verify.sh` with `OGV_DIR` set, after each task: PASS 21/21 (49 s). The visualizer loader test ran and passed, and the visualizer checkout's status did not change.

## Decisions Made

- The event used for "one event, several records" is `check-in-8850.json` (Sam Rivera, Room 205); the key followed up to BFO is Jane's `MobileKey_441`. The article names both.
- The article states that only Jane's stay has a role record and that events neither add nor end roles.

## Deviations from Plan

- `docs/README.md`: also corrected the Plan 001 row, which still said work was "still to be built".
- The visualizer checkout used for the conformance test is at commit 18f1755, not the pinned 76f39d7. It was not changed. The screenshots from plan 01-08 were built from 76f39d7.

## Pending human verification

- Read `articles/why-four-tiers-in-a-hotel.md` and check each claim against the command shown for it (roadmap criterion 5). Nothing should go beyond what a command or file in the repository does.
- From 01-08: open the three images under `docs/assets/article/` (readable, no personal information). Node labels in two of them are too small to read at article width.
- From 01-07: load `output/hotel-spa.json` in the visualizer and confirm the spa graphs show with no error banner (roadmap criterion 4); read lessons 6 and 7 as a newcomer.
- Earlier plans' pending items (see their summaries) still stand.
- Publishing to Substack and pushing are the owner's actions. Nothing was pushed.

## Known Stubs

None.

## Threat Flags

None. The article holds repository-relative paths only, and all names in it are invented.

## Self-Check: PASSED

The article and its site copy exist; commits 039dd4c and cf1807a are ancestors of HEAD.

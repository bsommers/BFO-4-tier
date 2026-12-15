---
phase: 01-finish-the-class-demo
plan: 04
subsystem: course
tags: [lessons, pytest, harness, class]
requires: ["01-01", "01-03"]
provides:
  - "docs/class/conftest.py: `missing_files` and the `work` fixture"
  - "Lesson 1 (tier answers.json) and lesson 2 (guest as role) with start and solution folders"
  - "tests/system/test_lessons.py (T15), which covers every later docs/class/test_lesson_NN.py"
  - "docs/class/README.md: course index, visualizer setup, how a lesson works"
affects: [lessons 3-7, plans 01-05 to 01-07]
status: complete
commits: 3
plan_head_before: 862a3c7bfa6112ced5bd0b100a9977fe8e9bb637
plan_head_after: 927e68538a749bef47be33a3740ef619b46c4f03
actuals:
  tokens: 9700
  tasks: 3
  commits: 3
tech-stack:
  added: []
  patterns:
    - "checker = one `test_exercise(work: Path)` plus optional DIFFERS_ABOUT (full IRI strings), run by pytest with the `work` fixture and by the harness with start/solution paths"
    - "stale-copy check uses rdflib graph_diff (bnode safe) between solution .ttl and the main file of the same name"
key-files:
  created:
    - docs/class/README.md
    - docs/class/conftest.py
    - docs/class/01-why-four-tiers.md
    - docs/class/02-bfo-kinds-and-roles.md
    - docs/class/test_lesson_01.py
    - docs/class/test_lesson_02.py
    - docs/class/exercises/01/start/answers.json
    - docs/class/exercises/01/solution/answers.json
    - docs/class/exercises/02/start/ontology/tier3-hospitality.ttl
    - docs/class/exercises/02/start/data/hotel-ops.ttl
    - docs/class/exercises/02/solution/ontology/tier3-hospitality.ttl
    - docs/class/exercises/02/solution/data/hotel-ops.ttl
    - tests/system/test_lessons.py
  modified: []
key-decisions:
  - "A missing or incomplete work folder is a pytest setup failure carrying the copy command; checkers never read the main model in its place"
  - "Load errors in a learner's files (unknown term, bad overlay) become AssertionError with the loader message, so a start state fails by assertion"
  - "Lesson 2 checker keeps the evidence: five records typed mid:Person, Jane bears a hosp:GuestRole, GuestRole reaches BFO role, no findings at 2026-11-25T12:00:00Z"
requirements-completed: [CRS-01]
---

# Phase 1 Plan 04: Lesson mechanism and lessons 1-2 Summary

The course now has a fixed lesson form (page with five headings, start and solution folders, one `test_exercise`), a harness that proves every lesson fails on start and passes on solution, an index with visualizer setup, and lessons 1 (sort 11 terms into tiers) and 2 (guest is a role).

## Tasks

| Task | Result | Commit |
|------|--------|--------|
| 1 Lesson 1: conftest guard, answers.json, checker, page | done | 46da9ab |
| 2 T15 harness and course index | done | 2b61745 |
| 3 Lesson 2 folders, checker, page | done | 927e685 |

## Verification

- `scripts/verify.sh` on the remote Linux host: PASS 21/21 after Task 2 (42 s) and after Task 3 (36 s). `ruff check .` clean locally.
- Lesson 1 by hand: start fails on an assertion (11 unanswered terms), solved copy passes, an empty work folder fails with `copy the start folder first: cp -r docs/class/exercises/01/start output/lesson-01`. conftest.py is picked up when the lesson file is run by path (assumption A2 confirmed).
- Lesson 2 by hand: `o4t check ... --overlay` on the start folder prints `no findings`; pytest fails with `a class is still a kind of person`; the solution passes; following the page's exercise steps on the start copy passes; deleting `hosp:Guest` while records use it gives `error: hotel-ops.ttl: unknown term https://example.org/o4t/hosp#Guest` (exit 2), and the checker reports it as `your files do not load`.
- Mutation probe: changing one solution answer makes `test_passes_on_solution[lesson_01]` fail; restored.
- Visualizer setup, run in a scratch copy made with `git archive 76f39d7` (the pinned checkout was not touched): `pnpm install --frozen-lockfile` succeeded, `pnpm dev` served and `curl` returned 200 with the page title, the source has the header button "Load (.json / .ttl)", then the server I started was stopped and the copy removed. Port 5173 was already in use on this machine, so the check ran on port 5199; the README says to use the printed address if the port is taken.
- ontology/ and data/ are unchanged by this plan.

## Deviations from Plan

None - plan executed as written. Two small additions: the lesson checkers turn loader errors into AssertionError (so start states fail by assertion, T-01-11), and the harness also has a `test_there_are_lessons` guard so an empty parametrization cannot pass silently.

## Pending human verification

- Read `docs/class/01-why-four-tiers.md` as a newcomer (Python and git, no RDF) and do the exercise in the visualizer (D-08). Not done: needs a person and a browser.
- Follow "Before you start" in `docs/class/README.md` word for word in a new directory and open the address; confirm the header file button loads `output/hotel-4tier.json` and the worked example in lesson 1 (select `hosp:Room`, follow `rdfs:subClassOf`). The install, start and URL were checked headlessly only. The 01-01 browser check is also still pending.

## Known Stubs

- `docs/class/exercises/01/start/answers.json` holds `null` values: intentional, it is the exercise.
- `docs/class/README.md` links to pages for lessons 3-7 that do not exist yet; plans 01-05 to 01-07 add them (named in the plan context).

## Threat Flags

None. T-01-11 (answers.json: size cap, JSON only, duplicate keys, type and key checks), T-01-12 (invented data, repository-relative paths, no host names) and T-01-SC (no dependency added; the setup check installed only the visualizer's locked packages in a scratch copy) are mitigated.

## Self-Check: PASSED

All 13 files exist and commits 46da9ab, 2b61745 and 927e685 are in HEAD's history.

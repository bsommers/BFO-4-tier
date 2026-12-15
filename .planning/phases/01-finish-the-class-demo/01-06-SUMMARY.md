---
phase: 01-finish-the-class-demo
plan: 06
subsystem: course
tags: [lessons, pytest, sparql, shacl, class]
requires: ["01-04"]
provides:
  - "Lesson 3 (VLAN as information, no minting in another namespace), lesson 4 (merge guest records, who can open Room 204, SPARQL from zero) and lesson 5 (open world versus SHACL, R3 route)"
  - "start and solution folders and a checker for each of lessons 3-5; tests/system/test_lessons.py covers them with no edit"
affects: [lesson 7, plan 01-07, plan 01-09]
status: complete
commits: 3
plan_head_before: d1334568350ac6aa923aa3175c1c6e0b6beb9bae
plan_head_after: 38b098eeb33aefbbd2530aea4806e69093d54f54
actuals:
  tokens: 13200
  tasks: 3
  commits: 3
tech-stack:
  added: []
  patterns:
    - "start state is the main file edited to break one thing; solution is the main file, or the main file plus the one term named in DIFFERS_ABOUT"
key-files:
  created:
    - docs/class/03-middle-and-domain-tiers.md
    - docs/class/04-identity-and-sparql.md
    - docs/class/05-open-world-and-shacl.md
    - docs/class/test_lesson_03.py
    - docs/class/test_lesson_04.py
    - docs/class/test_lesson_05.py
    - docs/class/exercises/03/start/ontology/tier3-iot-security.ttl
    - docs/class/exercises/03/solution/ontology/tier3-iot-security.ttl
    - docs/class/exercises/04/start/data/hotel-ops.ttl
    - docs/class/exercises/04/start/data/smart-building.ttl
    - docs/class/exercises/04/solution/data/hotel-ops.ttl
    - docs/class/exercises/04/solution/data/smart-building.ttl
    - docs/class/exercises/05/start/data/security-network.ttl
    - docs/class/exercises/05/solution/data/security-network.ttl
  modified: []
key-decisions:
  - "Lesson 4 solution keeps the key issued to guest_spa_jane (DIFFERS_ABOUT MobileKey_441); the fix is the missing loyalty number, and the checker rejects re-issuing the key or repointing the reservation"
  - "Lesson 5 solution keeps the Guest_VLAN_204 to Lobby_VLAN route and drops only the route to a restricted VLAN"
  - "The CCO IRI base was confirmed against the CCO repository (https://www.commoncoreontologies.org/); the minted term is an invented name there, and the page says so"
requirements-completed: []
---

# Phase 1 Plan 06: Lessons 3-5 Summary

Lessons 3 to 5 are written, each with the five headings, a start and solution folder and a checker that fails on its start state and passes on its solution.

## Tasks

| Task | Result | Commit |
|------|--------|--------|
| 1 Lesson 3: VLANs are configuration; other people's namespaces are theirs | done | aa236d5 |
| 2 Lesson 4: one guest, three records; who can open Room 204 | done | d41673c |
| 3 Lesson 5: a stated claim is not a checked fact | done | 38b098e |

## Verification

- `scripts/verify.sh` on the remote Linux host (rsync of the working tree): PASS 21/21 in 36 s, run once after Task 3. `ruff check docs/class` clean, new checkers formatted. Locally `tests/system/test_lessons.py`: 31 passed.
- Lesson 3: start fails with "a term is minted in someone else's namespace"; following the page's exercise steps on the start copy passes.
- Lesson 4: `o4t who-can-open Room_204 --at 2026-11-25T12:00:00Z` prints `no one` on the start folder and `data:guest_spa_jane data:MobileKey_441 data:Door_Lock_204` on the solution; start `check` reports R2 and the solution reports none. Mutation probes: re-issuing the key to guest_jane_doe fails, repointing res_8841 to guest_spa_jane without merging fails (the plan's own shell test), giving the namesake Jane's number as well fails, adding the loyalty number passes.
- Lesson 5: `o4t check` on the start folder exits 1 with two R3 lines (Guest_VLAN_204, Lobby_VLAN), the solution exits 0. Probes: removing the lobby's isolation claim fails, removing the route passes.
- Every command and output on the three pages was run and pasted from real output. ontology/ and data/ are unchanged.

## Deviations from Plan

None - plan executed as written. The CCO IRI marked [ASSUMED] was confirmed from the CCO repository before it was written. The `scripts/verify.sh` verify step was run once after all three tasks, not after each.

## Pending human verification

- Read lessons 3-5 as a newcomer (Python and git, no RDF) and do each exercise by hand; in particular check that lesson 4 teaches SPARQL well enough from zero and lesson 5 teaches SHACL (D-08). Not done: needs a person.

## Known Stubs

None. `docs/class/README.md` already links to lessons 6 and 7, which plan 01-07 adds.

## Threat Flags

None. T-01-14 (checkers load overlays only through `model.load_model`, which keeps the loader's checks, and report load errors as assertion failures), T-01-15 (lessons 4 and 5 state that the tool reports recorded facts, opens no door and enforces no isolation, and that no OWL reasoner runs) and T-01-SC (no package installed) are mitigated.

## Self-Check: PASSED

All 14 files exist and commits aa236d5, d41673c and 38b098e are in HEAD's history.

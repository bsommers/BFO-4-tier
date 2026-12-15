---
phase: 01-finish-the-class-demo
plan: 05
subsystem: docs
tags: [documentation, catalog, who-can-open, export, state, overlay]
requires: ["01-01", "01-03"]
provides:
  - "Command reference, how-to, manual and identity pages that match export, who-can-open, state chaining, --fresh and --overlay"
  - "README, changelog, output notes, architecture and Plan 001 records"
  - "Site catalog entries for `o4t export` and `o4t who-can-open ROOM`, regenerated docs/index.html"
affects: [lessons, article screenshots]
status: complete
commits: 3
plan_head_before: c944435171ac12481de46e91c6cc5294ad0a1b16
plan_head_after: 33eef22d2b25e0f80b4649de6748396222de11c3
actuals:
  tokens: 14000
  tasks: 3
  commits: 3
tech-stack:
  added: []
  patterns: [every command and output pasted into a page was run first, with repository-relative paths]
key-files:
  created: []
  modified:
    - docs/running.md
    - docs/how-to.md
    - docs/usermanual/03-the-sample-stay.md
    - docs/usermanual/07-troubleshooting-and-faq.md
    - docs/identity-and-access.md
    - README.md
    - CHANGELOG.md
    - output/README.md
    - docs/plans/001-four-tier-demo.md
    - docs/architecture.md
    - scripts/make_pages.py
    - docs/index.html
    - .planning/REQUIREMENTS.md
key-decisions:
  - "Documented the instance-source order (--data, then seed for --fresh/--overlay, then the state file, then data/) in one section of running.md and linked to it from other pages"
requirements-completed: [CLI-01, EXP-01]
---

# Phase 1 Plan 05: Documentation for export, who-can-open, state and overlay Summary

The running, how-to, manual, identity, README, architecture and Plan 001 pages now describe `o4t export`, `o4t who-can-open`, state-file chaining, `--fresh` and `--overlay` as they behave, and the site catalog lists both new commands.

## Tasks

| Task | Result | Commit |
|------|--------|--------|
| 1 User-facing pages (running, how-to, manual 03 and 07, identity-and-access) | done | 7622641 |
| 2 README, CHANGELOG, output/README, Plan 001, architecture | done | d0ed708 |
| 3 Catalog entries and regenerated docs/index.html | done | 33eef22 |

## Verification

- Every command added to a page was run first: who-can-open (seed and after check-out), export, apply (refused, applied, replayed), chained check, `--fresh`, `--data` with `--fresh` (exit 2), overlay (ok, missing, top-level files, empty), bad room, bad name, no timezone, corrupt state file.
- Task automated greps pass (new strings present; "Not yet", the `--data output/state` chaining example and "does **not** merge" are gone).
- `scripts/verify.sh --quick`: PASS 20/20. `scripts/verify.sh` (all stages): PASS 21/21, run on the local machine (docs-only change, 45 s). `tests/unit/test_pages.py`: 4 passed (index current, local links resolve).
- No absolute path or host name appears in the edited pages.

## Deviations from Plan

**1. [Rule 1 - Bug in a claim I had drafted] identity-and-access example**
- **Found during:** Task 1
- **Issue:** My first draft said the sample reservation names `guest_booking_j_doe`; the data shows both the key and reservation 8841 name `guest_jane_doe`.
- **Fix:** Rewrote the paragraph to say both name `guest_jane_doe`, and that the merge applies when they name different records of one loyalty number. Caught before commit.

**2. [Scope-adjacent] `.planning/REQUIREMENTS.md`:** removed the stale "not yet on the command line" wording from CLI-01 (already marked complete). Included in the final docs commit.

**3. [Observation, not changed]** `o4t apply` prints an absolute path (`-> /...//output/state/state.ttl`) in its `applied:` line. The pages show the repository-relative path instead; the CLI output itself is unchanged (out of scope for a docs plan).

**4. [Observation, not changed]** `ruff format --check scripts/make_pages.py` reports pre-existing formatting drift in the CATALOG block; `verify.sh` lint passes. Not reformatted.

## Pending human verification

None for this plan. (01-01's browser check of `output/hotel-4tier.json` in the visualizer is still pending.)

## Known Stubs

None.

## Threat Flags

None. T-01-13 mitigated: pasted output uses repository-relative paths and no host or user names. T-01-SC: nothing installed.

## Self-Check: PASSED

Edited files exist; commits 7622641, d0ed708 and 33eef22 are ancestors of HEAD.

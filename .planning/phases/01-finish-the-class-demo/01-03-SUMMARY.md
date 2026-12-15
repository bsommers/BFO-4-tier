---
phase: 01-finish-the-class-demo
plan: 03
subsystem: cli
tags: [who-can-open, identity, state, overlay]
requires: ["01-01"]
provides:
  - "`o4t who-can-open ROOM --at TIME` with guest merging (D-05)"
  - "model.py: model_files, load_model, resolve_data, ROOT"
  - "State chaining, `--fresh`, `--overlay DIR` (D-06)"
  - "tests/conftest.py isolating cli.STATE_DIR"
affects: [lessons 2-7, lesson 4, lesson 6]
status: complete
commits: 2
plan_head_before: 711537b80fd889f82ae5b216ba2f5d51e13a5419
plan_head_after: 1148271273c69a470048fd2e37f5fc65c47f2cf8
actuals:
  tokens: 17000
  tasks: 2
  commits: 2
tech-stack:
  added: []
  patterns: [resolve_data order (explicit, seed for fresh/overlay, state, seed), STATE_DIR read at call time]
key-files:
  created:
    - src/ontology4tier/model.py
    - tests/conftest.py
  modified:
    - src/ontology4tier/access.py
    - src/ontology4tier/cli.py
    - data/hotel-ops.ttl
    - tests/unit/test_access.py
    - tests/torture/test_cli.py
    - tests/system/test_events.py
key-decisions:
  - "who_can_open runs the query on merge_guests(graph) and maps each key's issuedTo records back through canonical()"
  - "check, who-can-open and apply continue from the state file by default and name it on stderr"
  - "--data and --fresh are mutually exclusive (argparse, exit 2); export does not read state"
requirements-completed: [CLI-01]
---

# Phase 1 Plan 03: who-can-open, state chaining and overlay Summary

`o4t who-can-open Room_204 --at TIME` answers as `check` would (guests merged by shared non-blank loyalty number only), and runs now chain through `output/state/state.ttl` with `--fresh` to reset and `--overlay DIR` to load learner files.

## Tasks

| Task | Result | Commit |
|------|--------|--------|
| 1 who_can_open merging (D-05), stay-in-progress comment (D-07) | done | 55b57ce |
| 2 Command, state file, `--fresh`, `--overlay` (D-06) | done | 1148271 |

## Verification

- Targeted pytest runs: 84 passed.
- `scripts/verify.sh` on the remote Linux host: PASS 20/20 (42 s), and PASS 20/20 (35 s) with an existing `output/state/state.ttl` present. Local run with OGV_DIR set: PASS 20/20 (46 s).
- Hand check on the host with a state file present: `o4t check` names the state file on stderr; `who-can-open ... --fresh` prints `data:guest_jane_doe data:MobileKey_441 data:Door_Lock_204`.

## Deviations from Plan

**1. [Process] The two commits do not split exactly along task lines.** The `who-can-open` subcommand and the state/overlay options live in the same `cli.py`, so the command, `model.py`, `conftest.py` and all CLI tests landed in the second commit; the first holds `access.py`, its tests and the D-07 comment. No code bug involved.

**2. [Interpretation]** `run_apply`'s `--out` now defaults to `None` and resolves `cli.STATE_DIR` at call time (needed so tests can redirect it). `cli` still re-exports `ROOT` and `model_files` because existing tests import them from there.

Otherwise: plan executed as written.

## Pending human verification

None for this plan (the 01-01 browser check is still pending).

## Known Stubs

None.

## Threat Flags

None. T-01-07 (room name fullmatch plus initBindings), T-01-08 (merge only on non-blank loyalty numbers, namesake and blank-number tests), T-01-09 (state named on stderr, corrupt state exits 2 with no seed fallback) are mitigated and tested.

## Self-Check: PASSED

model.py and tests/conftest.py exist; commits 55b57ce and 1148271 are ancestors of HEAD.

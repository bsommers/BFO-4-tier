---
phase: "01"
slug: "finish-the-class-demo"
status: draft
nyquist_compliant: false
wave_0_complete: false
created: "2026-12-14"
---

# Phase 01 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest (>=8) via uv, plus ruff |
| **Config file** | `pyproject.toml`; `scripts/verify.sh` discovers `tests/<tier>/test_*.py` |
| **Quick run command** | `scripts/verify.sh --quick` |
| **Full suite command** | `scripts/verify.sh` (set `OGV_DIR` for the loader test) |
| **Estimated runtime** | not measured; T14 alone about 25 s |

## Sampling Rate

- **After every task commit:** `scripts/verify.sh --quick` plus the task's test file
- **After every plan wave:** `scripts/verify.sh`
- **Before `/gsd-verify-work`:** full suite green, once with `OGV_DIR` set

## Per-Task Verification Map

Task IDs are filled in from the PLAN files; until then the map is by requirement.

| Requirement | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|-------------|-----------------|-----------|-------------------|-------------|--------|
| EXP-01 | identical bytes, schema match (T12) | integration | `uv run pytest -q tests/integration/test_export_scene.py` | ❌ W0 | ⬜ pending |
| EXP-02 | no writes into the visualizer; reported skip (T13) | system | `uv run pytest -q -rs tests/system/test_export_loader.py` | ❌ W0 | ⬜ pending |
| EXP-03 | 5,000 instances under 30 s (T14) | stress | `uv run pytest -q tests/stress/test_scale.py` | ❌ W0 | ⬜ pending |
| CLI-01 | exit codes, guest merge, state default, `--fresh` | torture/unit | `uv run pytest -q tests/torture/test_cli.py tests/unit/test_access.py` | ✅ extend | ⬜ pending |
| CRS-01 | each lesson fails, then passes (T15) | system | `uv run pytest -q tests/system/test_lessons.py` | ❌ W0 | ⬜ pending |
| PUB-01 | links and images resolve | unit | `uv run pytest -q tests/unit/test_pages.py` | ✅ | ⬜ pending |

## Wave 0 Requirements

- [ ] The four new test files above and `tests/system/load_scene.mjs`
- [ ] `tests/conftest.py` — autouse state-isolation fixture
- [ ] `schemas/scene-1.0.0.schema.json`
- [ ] `jsonschema` as a dev dependency (after a human-verify checkpoint)

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Hotel model looks right in the visualizer | EXP-02 | visual | Load the exported scene in the UI |
| Lessons readable without RDF knowledge | CRS-01 | judgement | Read the lessons as a newcomer (D-08) |
| Each article claim is true | PUB-01 | judgement | Check each claim against a command |

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] No 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending

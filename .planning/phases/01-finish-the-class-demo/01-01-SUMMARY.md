---
phase: 01-finish-the-class-demo
plan: 01
subsystem: export
tags: [rdflib, json-schema, scene-document, visualizer]
requires: []
provides:
  - "`o4t export` writing a schemaVersion 1.0.0 scene document"
  - "schemas/scene-1.0.0.schema.json (additionalProperties false)"
  - "Conformance test running the visualizer's own parseJsonIr"
affects: [lesson 1, lesson 7, article screenshots]
status: complete
commits: 2
plan_head_before: 2aa8c8e875d833413de97f7fde23a81b62390f37
plan_head_after: 44e9695ea611614214fc94843fff4ded751882c3
actuals:
  tokens: 21000
  tasks: 3
  commits: 2
tech-stack:
  added: [jsonschema (dev group only)]
  patterns: [per-file parts so tier and graphId come from the defining file, atomic write via os.replace]
key-files:
  created:
    - src/ontology4tier/export.py
    - schemas/scene-1.0.0.schema.json
    - tests/system/load_scene.mjs
    - tests/system/test_export_loader.py
    - tests/integration/test_export_scene.py
  modified:
    - src/ontology4tier/loader.py
    - src/ontology4tier/cli.py
    - pyproject.toml
    - uv.lock
key-decisions:
  - "load_parts parses with bind_namespaces=\"none\" (from Task 1)"
  - "jsonschema approved by the user as a development-only dependency; runtime dependencies unchanged"
  - "Only NodeShapes with sh:targetClass become shape nodes, in graph `shapes` (tier 3)"
requirements-completed: [EXP-01, EXP-02]
---

# Phase 1 Plan 01: `o4t export` Summary

`o4t export` writes a deterministic scene document that the visualizer's own `parseJsonIr` accepts, validated against a strict JSON Schema and including the R1-R4 rule shapes.

## Tasks

| Task | Result | Commit |
|------|--------|--------|
| 1 Tracer: export, loader.load_parts, CLI, visualizer loader test | done | 2ec9efb |
| 2 Approve jsonschema dev dependency | approved by the user ("yes") | n/a |
| 3 Schema, shape nodes, T12 | done | 44e9695 |

## Verification

- `uv run pytest -q tests/integration/test_export_scene.py`: 9 passed.
- With OGV_DIR set (visualizer pinned at 76f39d7, run locally, checkout status unchanged): `tests/system/test_export_loader.py` passed. Without OGV_DIR: reported SKIPPED "OGV_DIR not set".
- `scripts/verify.sh` with OGV_DIR set: PASS 18/18.
- Ran on the local machine; the visualizer checkout lives here and the remote Linux box was not needed for these quick runs.

## Pending human verification

Task 3 human-check not done by the agent: run `uv run o4t export`, load `output/hotel-4tier.json` with the file button in the visualizer, and confirm no error banner, four tiers with nine graphs (eight model files plus rules), and that MobileKey_441 can be selected with its lineage reaching BFO.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] `ruff format` reformatted three unrelated test files**
- **Found during:** Task 3
- **Fix:** Reverted tests/unit/test_access.py, test_identity.py, test_pages.py with `git checkout -- <file>`; they were not part of this plan and are not committed. (Pre-existing formatting drift, out of scope.)

Otherwise: plan executed as written.

## Known Stubs

None.

## Threat Flags

None.

## Self-Check: PASSED

All created files exist; commits 2ec9efb and 44e9695 are ancestors of HEAD.

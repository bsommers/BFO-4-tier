---
phase: 01-finish-the-class-demo
reviewed: 2026-12-16T04:51:36Z
depth: standard
scope: "plan 01-10, git diff ffd2333..422972e -- src tests"
files_reviewed: 3
files_reviewed_list:
  - src/ontology4tier/rules.py
  - tests/integration/test_rules.py
  - tests/stress/test_scale.py
findings:
  critical: 0
  warning: 2
  info: 3
  total: 5
status: issues_found
---

# Phase 1: Code Review Report (plan 01-10)

## Summary

No case was found where reusing prepared queries changes a finding on the current call path. Two
warnings remain: T14 can time a different `o4t` from the code under test, and the query cache is
wrong for callers that pass their own namespaces (no current caller does).

What was checked for equivalence:

- **Call path.** pyshacl 0.40.2 (`validate`, no inference, no ontology graph, not advanced) validates
  the given graph in place. Its `DataGraph.query` forwards to `_PreparedGraph.query`, and SPARQL
  constraints pass only the query text and `initBindings`.
- **Bindings.** rdflib 7.6.0 translates a query without looking at `initBindings`; `evalQuery`
  builds a new context for each call. String and prepared paths translate the same way.
- **Shared store.** The second `Graph` has the merged graph's identifier, so it sees the same
  triples (368 of 368 on the seed data) and leaves its namespaces unchanged. `remove` and `add` of the
  clock triple touch only the merged copy, not the caller's graph.
- **Comparison run.** 400 randomly broken copies of the seed data (362 with findings) gave identical
  `check` results with `_PreparedGraph` and with a plain `Graph` subclass.
- **Tests.** `tests/integration/test_rules.py`: 61 passed. The two-stay tests reach all nine SPARQL
  constraints. T14 passed three times at 7.2 to 7.5 s with the project environment on `PATH`.

## Narrative Findings (AI reviewer)

## Warnings

### WR-01: T14 takes `o4t` from `PATH`, not from the environment under test

**File:** `tests/stress/test_scale.py:64-65`

**Issue:** `shutil.which("o4t")` returns the first `o4t` on `PATH`. Run as `.venv/bin/python -m pytest`
without activating the environment, T14 fails with "o4t is not installed" although the script is next
to the interpreter (reproduced). If another `o4t` is on `PATH` (a global tool install, another
checkout's environment), T14 times that one and can pass while this code is over budget.
`uv run pytest` is not affected. `tests/torture/test_cli.py:97` uses the same lookup.

**Fix:**

```python
import sysconfig

command = shutil.which("o4t", path=sysconfig.get_path("scripts"))
assert command, "o4t is not installed in this environment"
```

### WR-02: The prepared-query cache is keyed by text only

**File:** `src/ontology4tier/rules.py:45-53`

**Issue:** Prefixes are resolved when the query is first prepared, from `initNs` or the graph's
namespaces. The key is the text alone, so a later call with the same text and a different `initNs`
silently gets the first call's result. Reproduced: `SELECT ?o WHERE { ?s x:p ?o }` with `x:` bound to
`urn:a:` and then to `urn:b:` returned `A` both times. A `base` keyword is likewise ignored once the
query is prepared, and so is a later change of the graph's namespaces.

No finding is affected today: pyshacl 0.40.2 passes no `initNs`, and writes `PREFIX` lines into each
constraint query. `pyproject.toml` allows any later pyshacl, and the override claims the full
`Graph.query` signature.

**Fix:** Cache only the case that is actually used, and let rdflib handle the rest.

```python
if isinstance(query_object, str) and initNs is None and not kwargs:
    ...
```

## Info

### IN-01: T14's export assertions cannot fail

**File:** `tests/stress/test_scale.py:98-99`

**Issue:** `to_scene` raises when nodes or edges exceed the maximums, so a zero exit already implies
both assertions. There is no lower bound, so an export that drops the instances still passes and is
faster. This predates plan 01-10.

**Fix:** Add `assert len(doc["nodes"]) >= len(typed)` (5,059 nodes are written today).

### IN-02: `os.getloadavg` does not exist on Windows

**File:** `tests/stress/test_scale.py:92`

**Issue:** The load figure in the log line raises `AttributeError` on Windows before any assertion
runs. The project states no supported platforms.

**Fix:** Print the load only when `hasattr(os, "getloadavg")`.

### IN-03: T14's data never runs the two R3 SPARQL constraints

**File:** `tests/stress/test_scale.py:30-59`

**Issue:** The generated data has no guest or restricted VLAN, so `R3-guest-isolated` and
`R3-guest-route` have no focus nodes. The measured time says nothing about their cost, which uses
property paths and grows with guest VLANs times restricted VLANs.

**Fix:** State this in the docstring, or add some VLANs to the generated data in a later change.

---

_Reviewer: Claude (gsd-code-reviewer)_
_Depth: standard_

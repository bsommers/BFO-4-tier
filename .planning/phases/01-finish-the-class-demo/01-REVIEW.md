---
phase: 01-finish-the-class-demo
reviewed: 2026-12-16T00:45:00Z
depth: standard
files_reviewed: 25
files_reviewed_list:
  - src/ontology4tier/access.py
  - src/ontology4tier/cli.py
  - src/ontology4tier/export.py
  - src/ontology4tier/loader.py
  - src/ontology4tier/model.py
  - schemas/scene-1.0.0.schema.json
  - scripts/capture-article.mjs
  - tests/system/load_scene.mjs
  - docs/class/conftest.py
  - docs/class/test_lesson_01.py
  - docs/class/test_lesson_02.py
  - docs/class/test_lesson_03.py
  - docs/class/test_lesson_04.py
  - docs/class/test_lesson_05.py
  - docs/class/test_lesson_06.py
  - docs/class/test_lesson_07.py
  - tests/conftest.py
  - tests/integration/test_export_scene.py
  - tests/stress/test_scale.py
  - tests/system/test_events.py
  - tests/system/test_export_loader.py
  - tests/system/test_lessons.py
  - tests/torture/test_cli.py
  - tests/unit/test_access.py
  - tests/unit/test_export.py
findings:
  critical: 0
  warning: 7
  info: 7
  total: 14
status: issues_found
---

# Phase 01: Code Review Report

**Reviewed:** 2026-12-16T00:45:00Z
**Depth:** standard
**Files Reviewed:** 25
**Status:** issues_found

## Summary

Reviewed the phase 01 changes from `2aa8c8e` to `HEAD`: the `export` and `who-can-open` commands, the state-file and overlay model selection, the scene schema, the two Node scripts, the lesson checkers and the changed tests. Called code outside the diff (`identity.py`, `rules.py`, `events.py`, the query and the shapes) was read for context.

No blocker was found on the shipped data. Seven warnings concern inputs the new commands accept silently and then answer wrongly or export wrongly: stray files in the state folder, relative IRIs, a mistyped `--data`, a file named `shapes.ttl`, and extra labels or comments. WR-01 to WR-05 were reproduced with temporary inputs outside the repository. The full test suite was not run.

## Narrative Findings (AI reviewer)

## Warnings

### WR-01: `check` and `who-can-open` load every `.ttl` file in the state folder, not only `state.ttl`

**File:** `src/ontology4tier/model.py:58-60` (with `src/ontology4tier/cli.py:36-44`)
**Issue:** When `output/state/state.ttl` exists, `resolve_data` returns the folder, and `model_files` globs all `*.ttl` in it. The command reports `using state file .../state.ttl` but also merges any other file there. Reproduced: a copy of an earlier state saved as `backup.ttl` beside `state.ttl` turns a clean `check` (exit 0) into R1, R2 and R4 violations. `who-can-open` answers from the same merged facts. `apply` refuses such a folder (`cli.py:79-81`), so the commands disagree.
**Fix:** Apply the guard when the state is resolved:
```python
state = state_dir / "state.ttl"
if state.is_file():
    others = sorted(p.name for p in state_dir.glob("*.ttl") if p.name != state.name)
    if others:
        raise ValueError(f"{state_dir} holds other data ({others[0]}) beside state.ttl")
    return state_dir, state
```

### WR-02: A relative IRI puts the absolute working-directory path into the exported file

**File:** `src/ontology4tier/loader.py:46-47`, `src/ontology4tier/export.py:106-112`
**Issue:** Each file is parsed from a string with no base IRI, so rdflib resolves `<guest_rel>` or `<#x>` against the current working directory. Reproduced: the export then holds `file://<working directory>/guest_rel` in node `id`, `uri` and edge fields. The loader accepts it. The export is a file meant to be shared, so it can disclose the user's folder names. It also breaks the stated guarantee that the same files give the same bytes: running from another folder changed the output. The test at `tests/integration/test_export_scene.py:138-141` covers only the seed data.
**Fix:** Reject resolved file IRIs in `load_parts`:
```python
for path, part in parts:
    for triple in part:
        if any(isinstance(t, URIRef) and str(t).startswith("file:") for t in triple):
            raise LoadError(path.name, "relative IRI; write the full IRI or a prefixed name")
```

### WR-03: A mistyped `--data` folder is ignored when `--overlay` supplies instance files

**File:** `src/ontology4tier/model.py:23`, `src/ontology4tier/model.py:35-36`
**Issue:** A missing or wrong `data` directory globs to nothing. The only check is that the merged instance set is not empty, so overlay files satisfy it. Reproduced: `check --data <nonexistent> --overlay <copy of the data files>` prints `no findings` and exits 0. A partial overlay gives an answer about a partial model.
**Fix:** Validate the directory before merging the overlay:
```python
instances = _turtle_files(data)
if not instances:
    raise ValueError(f"no .ttl files in {data}")
```

### WR-04: A model file named `shapes.ttl` is silently absorbed into the rules graph

**File:** `src/ontology4tier/export.py:205-207`, `src/ontology4tier/export.py:282-283`
**Issue:** The duplicate-graph check covers file-derived ids only, not the reserved `shapes` id. `graphs["shapes"]` is then overwritten with `SHAPES_GRAPH`. Reproduced with `data/shapes.ttl` in an overlay: its node is exported with `tier` 4 and `graphId` `shapes`, while that graph says tier 3 and "Rules R1-R4". The user's graph disappears, and node and graph tiers disagree.
**Fix:**
```python
names = [SHAPES_GRAPH["id"]] + [info[0] for info, _, _ in files]
```

### WR-05: The export silently drops all but one label and comment, and ignores language

**File:** `src/ontology4tier/export.py:102-103`, `src/ontology4tier/export.py:250-264`
**Issue:** `smallest` picks the alphabetically first string regardless of language. `RDFS.label` and `RDFS.comment` are then excluded from `properties`, so the other values appear nowhere. Reproduced: `rdfs:comment "b", "a"` exports only `a`. With `"Zimmer"@de, "Room"@en` the German value is lost, and another pair could make the non-English one the label. For a BFO term, an added label in another language can also change its node `id` (line 110-111).
**Fix:** Prefer an untagged or `@en` value, and keep the values not chosen in `properties` (or join multiple comments into `description`).

### WR-06: Rule node text shows raw SHACL placeholders

**File:** `src/ontology4tier/export.py:163-175`
**Issue:** `constraints` copies `sh:message` verbatim. The seed export contains `not declared isolated from {?other}`, `has a route to {?other}` and `active, but {?lock} is not on the reserved room`. These templates are filled only in validation results, so the visualizer shows broken text.
**Fix:**
```python
messages = {
    re.sub(r"\{[?$](\w+)\}", r"<\1>", str(m))
    for part in parts
    for m in shapes.objects(part, SH.message)
}
```

### WR-07: T15 "fails on start" accepts a failure for any reason

**File:** `tests/system/test_lessons.py:59-61`
**Issue:** The test passes on any `AssertionError`. The checkers turn load errors into `AssertionError` (`load_work`), so a start folder that no longer parses, or that drifted from the main model, still satisfies it. Start copies are also never compared with the main files; only solution copies are (lines 94-111). The current start folders do fail for their intended reasons.
**Fix:** Give each checker an expected message fragment and assert it:
```python
module = checker(number)
with pytest.raises(AssertionError, match=module.START_FAILURE):
    module.test_exercise(folder(number, "start"))
```

## Info

### IN-01: Temporary file handling in `export` and `apply`

**File:** `src/ontology4tier/cli.py:97-99`, `src/ontology4tier/cli.py:115-120`
**Issue:** The fixed name `<out>.tmp` overwrites and then deletes any existing file of that name. Concurrent runs share it, and concurrent `apply` runs that now continue from one state can lose an update. `apply` also leaves `state.ttl.tmp` behind on failure.
**Fix:** Use `tempfile.NamedTemporaryFile(dir=out.parent, delete=False)` with `try/finally` in both places.

### IN-02: Some property declarations are drawn as instances

**File:** `src/ontology4tier/export.py:43-52`
**Issue:** A term typed only `owl:FunctionalProperty`, `owl:TransitiveProperty` or `owl:SymmetricProperty` is not hidden and becomes an `instance` node. No shipped file does this.
**Fix:** Add the OWL property-characteristic types to `HIDDEN_TYPES`.

### IN-03: File name order decides which same-tier graph owns a node

**File:** `src/ontology4tier/export.py:203-219`
**Issue:** If a new data file sorts before `hotel-ops.ttl` and adds a type to a hotel guest, the guest moves to the new graph. A learner's domain can then appear to take over hotel nodes.
**Fix:** Order files listed in `GRAPHS` before unlisted files within a tier.

### IN-04: The copy advice nests folders when the work folder already exists

**File:** `docs/class/conftest.py:36-42`
**Issue:** If `output/lesson-NN` exists but lacks a file, the suggested `cp -r` creates `output/lesson-NN/start`, and the same failure repeats.
**Fix:** When the folder exists, say to remove it first.

### IN-05: Redundant assertion in lesson 4

**File:** `docs/class/test_lesson_04.py:59-62`
**Issue:** `merged` is `canonical` of an already merged graph. Line 62 adds no real coverage beyond line 61.
**Fix:** Remove both lines that use `merged`.

### IN-06: `load_work` is copied into five checkers

**File:** `docs/class/test_lesson_02.py:26`, `test_lesson_03.py:26`, `test_lesson_04.py:30`, `test_lesson_05.py:21`, `test_lesson_06.py:26`
**Issue:** The five identical functions can drift apart.
**Fix:** Move it to a shared helper module that both pytest and `test_lessons.py` can import.

### IN-07: Screenshot script robustness

**File:** `scripts/capture-article.mjs:27-31`, `scripts/capture-article.mjs:72-87`
**Issue:** If the browser fails to launch, the temporary folder is left behind because the launch is outside `try`. Node selection matches by label and uses the first matching button, so duplicate labels could lead to the wrong node.
**Fix:** Launch inside `try` with `browser?.close()`, and fail if a target or start label is not unique.

---

_Reviewed: 2026-12-16T00:45:00Z_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: standard_

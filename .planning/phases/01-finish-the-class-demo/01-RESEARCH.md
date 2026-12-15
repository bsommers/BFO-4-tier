# Phase 1: Finish the Class Demo - Research

**Researched:** 2026-12-14
**Domain:** Python CLI, RDF/SHACL (rdflib, pyshacl), JSON scene export to an external visualizer, self-study course material
**Confidence:** HIGH on the codebase, visualizer contract and timings; MEDIUM on the recommended designs

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

#### Lesson format
- **D-01:** Each lesson is checked by its own named pytest, which fails on the start state and passes after the solution (same mechanism as T15).
- **D-02:** Each lesson has its own start and solution folders of model files. The main model stays correct; students work on a copy; no lesson branches.
- **D-03:** Lesson 1 uses an answer file (tier per term, filled in while looking at the visualizer) checked by a test.
- **D-04:** Lessons are self-study: concept, worked example, exercise, hint and explanation of the answer.

#### Guest merging
- **D-05:** `who_can_open` merges guest records by loyalty number the same way `check` does. Lesson 4 teaches merging through its own start state, not through a gap in the released code.

#### State and stale key
- **D-06:** If a state file exists, `apply` and `check` continue from it by default; a reset option returns to the seed data. `who-can-open` should follow the same default.
- **D-07:** `data/` stays a stay in progress, with a comment saying so. Lesson 6's start folder supplies the check-out that leaves a key active.

#### Audience and scope
- **D-08:** Students know basic Python and git, not RDF. Lessons teach RDF, Turtle, SPARQL and SHACL from zero.
- **D-09:** Keep the 7 lessons of Plan 001 section 8; no setup lesson.
- **D-10:** Build a small spa domain as lesson 7's solution; article 2 shows what it changes, without editing Tiers 1-2.

### Claude's Discretion
- Export details, including `tier` and `graphId` for files not listed in Plan 001 section 4.1 (such as a learner's spa file).
- Folder names, reset option name, answer-file format.

### Deferred Ideas (OUT OF SCOPE)
None — discussion stayed within phase scope.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| EXP-01 | `o4t export` writes scene JSON `1.0.0`, matches `schemas/scene-1.0.0.schema.json`, byte-identical in any load order (T12) | Patterns 1-2, Pitfalls 1-3 |
| EXP-02 | Visualizer loader accepts it with `OGV_DIR`; otherwise reported skipped (T13) | Code Example 1 (tried this session) |
| EXP-03 | Check and export 5,000 instances under 30 s (T14) | Measured timings, Pitfall 4 |
| CLI-01 | `o4t who-can-open ROOM --at TIME` | Pattern 3, Pitfall 5 |
| CRS-01 | 7 lessons, each fails on start and passes after solution (T15) | Patterns 4-5, Pitfalls 6-7 |
| PUB-01 | Article "Why four tiers in a hotel" with screenshots from the export | Pattern 6, Pitfall 8 |
</phase_requirements>

## Summary

No new runtime technology is needed. Everything is built on the existing `ontology4tier` package with `rdflib` and `pyshacl`. The work is one new export module, a shared model-loading/state function in the CLI, one new command, lesson folders with checker tests, and an article.

Three things the phase description does not show will shape the plan. (1) The CLI can only replace Tier 4 (`--data`); ontology files always come from the repository, so lessons 2, 3 and 7 need a way to load a student's ontology files (an overlay option). (2) The export needs to know which file defined each node, and the merged graph that `load()` returns has lost that. (3) Applying `merge_guests` in `who_can_open` naively changes the reported guest IRI and breaks existing tests.

The risky assumptions were probed. The visualizer's `parseJsonIr` runs from outside its checkout through its installed Vite, with no files written there. `check` on 4,997 generated instances took 21.6 s (load 0.3 s) on a 24-core Linux host, so T14 passes without optimisation but with limited margin. The baseline `scripts/verify.sh` passed 16/16 stages.

**Primary recommendation:** Plan in this order: model loading (overlay + state) and `who-can-open`; export with schema and tests; lessons 1-7; article and screenshots.

## Project Constraints (from CLAUDE.md)

The repository has no `CLAUDE.md`. These come from the owner's agent instructions and Plan 001.

- Runtime dependencies are only `rdflib` and `pyshacl`. No server, Docker or network needed (Plan 001 section 5).
- Never write into the visualizer checkout. Read the pinned commit with `git show` / `git archive`.
- `scripts/verify.sh` passes at the end of every task. Each task starts with its failing tests.
- All people, rooms and addresses are invented.
- Temporary and build output (venvs, node_modules, visualizer builds) goes to an on-disk scratch area, never the RAM-backed `/tmp`.
- Run builds, test suites and benchmarks on the remote Linux build host when reachable; fall back to local and say so.
- No machine names or local paths in publishable files (`.planning/` is git-tracked).

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Scene export | CLI / Python library (`export.py`) | Visualizer (display only) | This repo owns the model (Plan 001 section 3) |
| Scene format contract | `schemas/` in this repo | Visualizer loader (conformance) | Tests must run without the visualizer |
| Access question, identity merge | Python library (`access.py`, `identity.py`) | SPARQL file | Same merge as `check` (D-05) |
| State between runs | CLI (`cli.py`) | Filesystem `output/state/` | Library functions stay pure (graph in, graph out) |
| Lesson checking | pytest | Shared loader in the package | D-01 |
| Screenshots | Build of pinned visualizer in scratch area | Playwright script | No writes into the checkout |

## Standard Stack

### Core
| Library | Version | Purpose | Why |
|---------|---------|---------|-----|
| rdflib | 7.6.0 installed (`>=7`) | Parsing, SPARQL, serialisation | Already used; runtime limit |
| pyshacl | 0.40.2 (`>=0.40.2`) | Rules R1-R4 | Already used; runtime limit |
| stdlib `json`, `argparse` | Python `>=3.12` | Export and CLI | No dependency needed |

[VERIFIED: probe of the project environment this session]

### Supporting (development only)
| Library | Version | Purpose | When |
|---------|---------|---------|------|
| pytest, ruff | existing dev group | Tests, lint | Always |
| `jsonschema` [WARNING: flagged as suspicious — verify before using.] [ASSUMED] | 4.26.0 on PyPI | Validate exports against the schema file | Add to `[dependency-groups] dev` only, after checkpoint |
| `playwright-core` [WARNING: flagged as suspicious — verify before using.] | 1.66.0 on npm | Screenshots; already named in `scripts/capture-visualizer.mjs` | `npm i --no-save`, not a project dependency |

`jsonschema` is not currently installed or in `uv.lock`, so T12 "matches schema" needs it (or a hand-written validator, which would not actually exercise the schema file).

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Vite `ssrLoadModule` for T13 | Node type stripping plus a resolve hook | The loader uses extensionless imports; Vite is what Plan 001 specifies and it works |
| jsonschema | Hand-written validator | No new package, but the schema file goes untested |

**Installation:** `uv add --group dev jsonschema`

## Package Legitimacy Audit

| Package | Registry | Age | Downloads | Source Repo | Verdict | Disposition |
|---------|----------|-----|-----------|-------------|---------|-------------|
| jsonschema | PyPI | latest release 2026-01-07 | unknown to the seam | github.com/python-jsonschema/jsonschema | SUS (`unknown-downloads`) | Flagged, `checkpoint:human-verify` |
| playwright-core | npm | latest release 2026-12-10 | 223M/week | github.com/microsoft/playwright | SUS (`too-new`) | Flagged, checkpoint; no postinstall script |

Removed as SLOP: none. Both verdicts look like heuristic artefacts for well-known projects, but the gate still applies.

## Architecture Patterns

### Data flow

```
ontology/*.ttl ─┐
data/*.ttl ─────┼─> model files: [(path, tier, graphId, graph)]
  or state.ttl  │          │
--overlay DIR ──┘          ├─> merge ──> check / apply / who-can-open (merge_guests)
                           └─> to_scene(parts) + shapes ──> sorted JSON ──> output/hotel-4tier.json
                                                                 │
                                        jsonschema (tests)  <────┼────> parseJsonIr (OGV_DIR) ──> UI
```

### Recommended structure
```
src/ontology4tier/
├── model.py              # which files to load: seed, state, overlay (used by CLI, export, lessons)
├── export.py             # to_scene, dumps
schemas/scene-1.0.0.schema.json
docs/class/
├── README.md, 01-*.md ... 07-*.md
├── conftest.py           # `work` fixture: output/lesson-NN
├── test_lesson_01.py ... 07     # the named pytest students run
└── exercises/NN/{start,solution}/{ontology,data}/
tests/unit/test_export.py
tests/integration/test_export_scene.py     # T12
tests/system/test_export_loader.py, load_scene.mjs, test_lessons.py   # T13, T15
tests/stress/test_scale.py                 # T14
```

### Pattern 1: export keeps per-file provenance
Parse each file separately (split `loader.load` into a parts function plus the merge, so its validation still applies). Signature: `to_scene(parts) -> dict`; this departs slightly from Plan 001's `to_scene(graph)`, which cannot supply `tier`/`graphId`.

Rules (discretion areas, prescribed):
- **Defining file** of a subject: among files that give it an `rdf:type`, lowest tier then file name; otherwise among files where it is a subject. Never load order.
- **Listed files:** the eight `graphId`s of Plan 001 section 4.1 (`bfo-core`, `cco-bridge`, `hosp-domain`, `iot-sec-domain`, `vocabulary`, `hotel-ops`, `smart-building-iot`, `security-network`).
- **Unlisted files:** `graphId` = file stem (`tier3-spa`, `spa-ops`, `state`). `tier` = 4 for data files; for ontology files the `tierN-` name prefix, default 3.
- **Shapes:** parse `shapes/hotel.shacl.ttl` separately; one `kind: "shape"` node per `sh:NodeShape` that has `sh:targetClass`; `constraints` = sorted `sh:message` strings from it and its `sh:property` / `sh:sparql`; `graphId` `shapes`, tier 3.
- **Kinds:** `owl:Class` → `class`; instance whose class climbs to `obo:BFO_0000015` → `event`; else `instance`. Skip `owl:Ontology` subjects, properties and blank nodes.
- **ids:** prefixed name for schema terms (`hosp:Room`), local name for `data#` instances (`Room_204`). For BFO use `bfo:` + CamelCase label (`bfo:MaterialEntity`), matching the sample. Raise on a duplicate id.
- **Edges:** every IRI-to-IRI triple whose two ends are nodes, including `rdf:type` and `rdfs:subClassOf`; `id` = `source|predicate|target`.
- **Properties:** literals by local name (prefixed on collision); `rdfs:label` → `label`, `rdfs:comment` → `description`; several values → sorted list of strings; `Decimal` → float.
- **sourceRef:** file name only, never a path.
- `export` does not merge guests (students should see the records) and does not run `check`. It raises (exit 2) if over 10 MiB, 10,000 nodes or 40,000 edges.
- CLI: `o4t export [--out FILE] [--data DIR] [--overlay DIR]`, default `output/hotel-4tier.json`.

### Pattern 2: the scene contract
```ts
export type OntologyTier = 1 | 2 | 3 | 4;

export type NodeKind =
  | "class"
  | "property"
  | "shape"
  | "instance"
  | "event"
  | "subgraph";

export interface SubgraphDescriptor {
  readonly id: string;
  readonly label: string;
  readonly tier: OntologyTier;
  readonly domain?: string;
  readonly colorToken?: string;
  readonly description?: string;
}

export interface OntologyNode {
  readonly id: string;
  readonly uri?: string;
  readonly label: string;
  readonly tier: OntologyTier;
  readonly graphId: string;
  readonly kind?: NodeKind;
  readonly description?: string;
  readonly properties?: Readonly<
    Record<string, string | number | boolean | readonly string[]>
  >;
  readonly constraints?: readonly string[];
  readonly sourceRef?: string;
}

export interface OntologyEdge {
  readonly id: string;
  readonly source: string;
  readonly target: string;
  readonly predicate: string;
  readonly label?: string;
  readonly directed?: boolean;
  readonly metadata?: Readonly<Record<string, string | number | boolean>>;
}

export interface OntologySceneDocument {
  readonly schemaVersion: "1.0.0";
  readonly id: string;
  readonly title: string;
  readonly graphs: readonly SubgraphDescriptor[];
  readonly nodes: readonly OntologyNode[];
  readonly edges: readonly OntologyEdge[];
}
```
[VERIFIED: visualizer `src/model/ontologyGraph.ts:1-74`; unchanged from 76f39d7 to the current HEAD]

Limits, verbatim: `maxNodes: 10_000, maxEdges: 40_000, maxPayloadBytes: 10 * 1024 * 1024` [VERIFIED: visualizer `src/ingest/loader.ts:17-21`].

The loader also rejects duplicate node/edge/graph ids, unknown `graphId`, node tier differing from its graph's tier, and dangling edge ends [CITED: visualizer `src/model/ontologyGraph.ts`, `validateSceneDocument`]. JSON Schema cannot express these, so T12 must assert them in Python too. Make the schema strict (`additionalProperties: false`, draft 2020-12).

### Pattern 3: state and `who-can-open`
Current defaults, verbatim [VERIFIED: `src/ontology4tier/cli.py:85-91`]:
`checking.add_argument("--data", type=Path, default=ROOT / "data", ...)`, `"--out", type=Path, default=ROOT / "output" / "state"`; apply writes `target = out / "state.ttl"` (line 53).

Change `--data` to default `None` and resolve in one function:

| Condition | Instances read |
|-----------|----------------|
| `--data DIR` | DIR |
| `--fresh` or `--overlay` | seed `data/` (plus overlay) |
| `state.ttl` exists (`apply`: in `--out`; others: in `output/state/`) | the state file |
| otherwise | seed `data/` |

- Reset option: `--fresh`. On `check`/`who-can-open` it ignores state without deleting it; on `apply` it starts from seed and overwrites the state.
- Print which state file is in use on **stderr** (tests compare stdout exactly).
- A corrupt state file exits 2; never fall back silently to seed.
- `who-can-open ROOM`: ROOM is the local name (`Room_204`), validated with the same `[A-Za-z0-9_]{1,64}` pattern as events. One grant per line (guest, key, lock), `no one` when empty, exit 0; unknown room or naive time exit 2.
- **Merge:** run the query on `merge_guests(graph)`, then report the guest as the key's original `iot:issuedTo` (see Pitfall 5).

### Pattern 4: overlay folders (needed by lessons)
`--overlay DIR` with `DIR/ontology/` and `DIR/data/`: a file with the same name replaces the main one; a new name is added. Add it to `check`, `who-can-open` and `export`. Lesson folders hold **only the changed files**, so there is no full copy of the model to drift. Students run `cp -r docs/class/exercises/02/start output/lesson-02`.

Alternative for lesson 7 only: the learner drops new files into `ontology/` and `data/`. That edits the main model and does nothing for lessons 2-3, so it is not recommended.

### Pattern 5: one checker, two callers
Each `docs/class/test_lesson_NN.py` has one test taking a `work` directory (fixture: `output/lesson-NN`, failing with "copy the start folder first"). `tests/system/test_lessons.py` (T15) loads each module by path, as `tests/unit/test_pages.py:11-15` does with `spec_from_file_location`, calls the function with `start` (expects `AssertionError`) and `solution` (expects success). Students run `uv run pytest docs/class/test_lesson_02.py`. The project has `testpaths = ["tests"]`, so the student files do not run in the normal suite [ASSUMED for conftest pickup on an explicit path; confirm in the first lesson task].

`--import-mode=importlib` is set, so do not rely on importing sibling helper modules; put shared code in the package or in `conftest.py` fixtures.

Lesson designs:

| # | Start state | Passing check must assert |
|---|-------------|---------------------------|
| 1 | `answers.json` of `{"term": null}` | Each tier equals the tier `to_scene` gives that term (truth comes from the model). Students load the **exported** hotel file, not the built-in sample, which puts `InformationContentEntity` in Tier 1 |
| 2 | Overlay adds `hosp:Guest` under `mid:Person`, guests typed as it | No such subclass; Jane still a person and bears a `GuestRole`; no findings |
| 3 | `iot:VLAN` under `mid:NetworkNode`; a class minted in the CCO namespace | VLAN classes reach `obo:BFO_0000031`, not `BFO_0000040`; no subject in the CCO namespace; device classes still exist |
| 4 | Key issued to `guest_spa_jane`, whose record lacks the loyalty number | `who_can_open` returns one grant; namesake and Sam remain separate people |
| 5 | Guest VLAN routes to a second guest VLAN ("lobby Wi-Fi") which routes to POS | `check == []`, and all VLANs and `isolatedFrom` claims still present |
| 6 | Check-out record typed by hand: key still `isActive true` | Check-out record still present, key inactive, temporary data gone, `check == []` after it |
| 7 | Empty overlay with commented templates | Overlay has no tier 1/2 files; export has a tier-3 spa graph with a class reaching BFO, a tier-4 instance, and an edge to an existing hotel node; `check == []` |

Lesson 6 teaching point: after the check-out, `who-can-open` already says no (the query excludes checked-out stays) while the key is still marked active, so `check` reports R2. A variant with a mistyped check-out time also works and teaches time zones.

### Pattern 6: article and screenshots
- Build the pinned visualizer outside its checkout: `git -C "$OGV_DIR" archive 76f39d7 | tar -x -C <scratch>`, then `pnpm install --frozen-lockfile && pnpm build && pnpm exec vite preview`. Needs network.
- Load the export through the header file input (`accept=".json,.ttl,application/json,text/turtle"`); other file inputs exist in the stack panel, so select by `accept` [CITED: visualizer `src/ui/VisualizerShell.tsx` at 76f39d7].
- Put images in `docs/assets/article/`, not `docs/assets/screenshots/` (Pitfall 8). Link from the article as `](../docs/assets/article/x.webp)`.
- Demo facts the article may claim: `o4t apply events/check-in-8850.json` (room status, key, thermostat, lighting, VLAN, audit entry); `o4t check --at 2026-11-28T00:00:00Z` shows the R2 finding on `MobileKey_441`. `check-in-8841.json` is already recorded and prints `already applied`. There is no integration with real PMS, locks or network, and no OWL reasoning. `articles/why-you-need-4-tier-ontology.md` describes things the demo does not do (LinkML, live telemetry); do not carry those into lessons or article as demo features.

### Anti-patterns
- Using `graph.namespace_manager` of the merged graph for ids (auto-generated prefixes can depend on order). Build the prefix map from the files, sorted by name; `Graph(bind_namespaces="none")` avoids rdflib's default bindings [ASSUMED].
- Checkers that only assert "no findings": deleting the data passes them.
- Editing `data/` or `ontology/` to create a lesson state (D-02, D-07). D-07 only adds a comment.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead |
|---------|-------------|-------------|
| Guest merging in `who_can_open` | SPARQL loyalty join | `identity.merge_guests` |
| Scene validation in the visualizer sense | A Python port of the loader as the only check | Real `parseJsonIr` via Vite (T13), plus schema (T12) |
| Schema validation | Own validator | `jsonschema.Draft202012Validator` [CITED: python-jsonschema.readthedocs.io/en/stable/validate/] |
| Lesson pass/fail | A custom runner or `o4t lesson` command | pytest (D-01) |
| Event side effects in lessons/article | Hand-written state | `o4t apply` |

## Common Pitfalls

### 1. Output depends on the hash seed
rdflib iteration order can differ between processes, so two calls in one test process can agree while two runs do not. Sort every collection by string; serialise with `json.dumps(doc, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n"`, UTF-8, `newline="\n"`. T12 must run the export in subprocesses with different `PYTHONHASHSEED` and shuffled file order.

### 2. Literal forms
rdflib normalises `Z`: the lexical form of `startsAt` is `2026-11-24T15:00:00+00:00`, and the thermostat value is `21.0` [VERIFIED: probe run]. Tests should not expect the file's text.

### 3. State file collapses provenance
`state.ttl` holds all of Tier 4 in one file, so an export of it has a single data graph. Keep `export` on seed `data/` by default; `--data output/state` exports the state as graph `state`.

### 4. T14 margin
Measured (generated stays, 9 instances each, during the stay, no findings):

| Instances | load | check |
|-----------|------|-------|
| 542 | 0.0 s | 1.9 s |
| 1,262 | 0.1 s | 4.7 s |
| 2,522 | 0.1 s | 9.9 s |
| 4,997 | 0.3 s | 21.6 s |

Linear, but a slower machine could exceed 30 s, and `verify.sh` gains about 25 s. Use 556 stays (at least 5,000 instances), time load + check + export, and count the nodes and edges against the limits. Optimise only if it fails. `tests/stress/` holds only `.gitkeep` today.

### 5. Merging changes the reported guest
`merge_guests` rewrites to the lowest IRI. On the sample data the merged query returns `guest_booking_j_doe`, not `guest_jane_doe` [VERIFIED: probe run], which breaks `JANE = Grant(DATA.guest_jane_doe, DATA.MobileKey_441, DATA.Door_Lock_204)` [VERIFIED: `tests/unit/test_access.py:19`]. Match on the merged graph, report the original `issuedTo`.

### 6. Leftover state makes tests flaky
With D-06, a developer's `output/state/state.ttl` changes what `o4t check` returns. `tests/torture/test_cli.py::test_installed_command` runs the installed command without `--data` in a subprocess. Add `--fresh` to its cases, add an autouse fixture that points the in-process default state directory at `tmp_path`, and write explicit state tests. Also update the documented `apply ... --data output/state` chains.

### 7. Loader guard affects lessons
Any term under `https://example.org/o4t/` or BFO must be described by some loaded file, else exit 2 `unknown term` [CITED: `src/ontology4tier/loader.py`]. Spa terms need declarations; a start state must not trip this by accident; lesson text should explain the message.

### 8. Site tests couple docs to scripts
`tests/unit/test_pages.py:34-53` requires: every `articles/*.md` copied to `docs/articles/` and listed in `ARTICLES`; `index.html` current with `make_pages.py`; every `docs/assets/screenshots/*.webp` listed in `SHOTS` and referenced in the README. Adding the article means editing `ARTICLES` and running `python3 scripts/make_pages.py`. Catalog entries for `export` and `who-can-open` need the same.

### 9. Overlay files go stale
For lessons 2-5, add a test that each replaced solution file has the same triple set as the main file (or an explicitly listed difference).

### 10. Screenshot dependency install
`npm i --no-save playwright-core` at the repository root creates `node_modules/`, and only `site-src/node_modules/` is ignored. Install in the scratch area or add `/node_modules/` to `.gitignore`.

### Docs that must change with behaviour
`README.md` command table, `docs/running.md`, `docs/how-to.md`, `docs/usermanual/03` and `07` ("Is there a web interface or an export? Not yet"), `output/README.md`, `scripts/make_pages.py` catalog, `CHANGELOG.md`.

## Code Examples

### 1. Loader conformance from outside the checkout
Tried this session against the pinned loader files: a valid document printed `ok` (exit 0), a wrong version was rejected (exit 1), and no file in the checkout changed.

```js
// tests/system/load_scene.mjs  —  node load_scene.mjs <ogvDir> <scene.json> <cacheDir>
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
const [ogv, file, cache] = process.argv.slice(2);
const require = createRequire(join(ogv, "package.json"));
const vite = await import(pathToFileURL(require.resolve("vite")));
const server = await vite.createServer({
  root: ogv, configFile: false, cacheDir: cache, logLevel: "error",
  server: { middlewareMode: true, hmr: false, watch: null, ws: false },
  optimizeDeps: { noDiscovery: true, include: [] },
});
try {
  const { parseJsonIr } = await server.ssrLoadModule("/src/ingest/loader.ts");
  const r = parseJsonIr(readFileSync(file, "utf8"));
  console.log(r.ok ? "ok" : r.error);
  process.exitCode = r.ok ? 0 : 1;
} finally {
  await server.close();
}
```
In pytest: `OGV_DIR` unset → `pytest.skip("OGV_DIR not set")` (`verify.sh` runs with `-rs`, so the reason is logged); set but broken → fail. `cacheDir` must be outside the checkout.

### 2. who_can_open with merged identities
```python
# sketch for access.py
same = canonical(graph)
rows = merge_guests(graph).query(QUERY.read_text(encoding="utf-8"), initBindings=bindings)
return sorted(
    Grant(guest, key, lock)
    for merged_guest, key, lock in rows
    for guest in graph.objects(key, ISSUED_TO)   # original record, not the merged IRI
    if same(guest) == merged_guest
)
```

## Runtime State Inventory
Not a rename or migration phase. The one new runtime state consideration is an existing `output/state/state.ttl` (git-ignored) that becomes an input under D-06; see Pitfall 6.

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| uv, Python | all | ✓ (local and remote) | uv 0.8 / 0.13; Python 3.13.7 local | — |
| Node `>=22` | T13, screenshots | ✓ | 26.x | T13 skips without `OGV_DIR` |
| Visualizer checkout with `node_modules` | T13, screenshots | ✓ local; ✗ remote host | Vite 8.3.8 | Run T13 locally |
| pnpm | screenshot build | ✓ local | 12.21.0 | — |
| Chrome, ImageMagick `convert` | screenshots | ✓ local | — | Manual screenshots |
| `jsonschema` | T12 | ✗ | — | Add to dev group |

No blocking gaps.

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest (`>=8`) via uv, plus ruff |
| Config | `pyproject.toml` (`testpaths = ["tests"]`, `--import-mode=importlib`); `scripts/verify.sh` discovers `tests/<tier>/test_*.py` |
| Quick run | `scripts/verify.sh --quick` (lint, smoke, unit) |
| Full suite | `scripts/verify.sh`; with `OGV_DIR` set for the conformance test |

### Phase Requirements → Test Map
| Req | Behavior | Type | Command | Exists |
|-----|----------|------|---------|--------|
| EXP-01 | Schema match, identical bytes across seeds/order, loader invariants (T12) | integration | `uv run pytest -q tests/integration/test_export_scene.py` | ❌ Wave 0 |
| EXP-02 | `parseJsonIr` accepts, else reported skip (T13) | system | `uv run pytest -q -rs tests/system/test_export_loader.py` | ❌ Wave 0 |
| EXP-03 | 5,000 instances under 30 s (T14) | stress | `uv run pytest -q tests/stress/test_scale.py` (about 25 s) | ❌ Wave 0 |
| CLI-01 | Output, merge, exit codes, state default, `--fresh` | torture/integration | `uv run pytest -q tests/torture/test_cli.py tests/unit/test_access.py` | ✅ extend |
| CRS-01 | Each lesson fails then passes (T15) | system | `uv run pytest -q tests/system/test_lessons.py` | ❌ Wave 0 |
| PUB-01 | Article published, links and images resolve | unit | `uv run pytest -q tests/unit/test_pages.py` | ✅ |

Manual only: success criterion 2 (look at the loaded scene in the UI), lesson readability for a newcomer to RDF (D-08), and checking each article claim against a command.

### Sampling Rate
- Per task commit: `scripts/verify.sh --quick` plus the task's test file.
- Per wave and phase gate: `scripts/verify.sh` green; once with `OGV_DIR` after export.

### Wave 0 Gaps
- [ ] The four new test files above, `tests/system/load_scene.mjs`
- [ ] Autouse state-isolation fixture (`tests/conftest.py`)
- [ ] `schemas/scene-1.0.0.schema.json`
- [ ] `uv add --group dev jsonschema` (after checkpoint)

## Security Domain

| ASVS Category | Applies | Control |
|---------------|---------|---------|
| V2 Authentication | no | Local CLI |
| V3 Session Management | no | — |
| V4 Access Control | no (the model *describes* access; the tool enforces none) | Lessons and article must not imply enforcement |
| V5 Input Validation | yes | Room name regex; existing `load()` size/literal/unknown-term checks for overlay and state files; parse `answers.json` with `json.loads` and type-check |
| V6 Cryptography | no | — |

| Threat | STRIDE | Mitigation |
|--------|--------|------------|
| Room argument injected into SPARQL | Tampering | Keep `initBindings`; validate the name |
| Local paths leaking into exported JSON or captures | Information disclosure | `sourceRef` = file name; review screenshots and terminal captures |
| Partial or oversized export | DoS | Enforce limits; write via temp file and `os.replace` |
| Stale state hiding or inventing access results | Tampering | Name the state file on stderr; `--fresh` |
| Vite executing code from `OGV_DIR` | Elevation | Opt-in env var, `configFile: false` |

## State of the Art
Not applicable; no technology change. Deprecated in this repo after the phase: "no export yet" statements and the manual `--data output/state` chaining.

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | `jsonschema` is the right dev validator and is acceptable under the dependency rule (runtime only) | Stack | Owner rejects it; write a small validator |
| A2 | `docs/class/conftest.py` is picked up when a lesson file is run by path | Pattern 5 | Move fixture or files |
| A3 | `Graph(bind_namespaces="none")` behaves as described in rdflib 7.6 | Anti-patterns | Unstable prefixes; use a fixed table |
| A4 | `--fresh` (ignore, not delete) satisfies "a reset option returns to the seed data" | Pattern 3 | Rename or add deletion |
| A5 | "5,000 instances" means typed Tier 4 individuals in complete stays | Pitfall 4 | A different mix may be slower |

## Open Questions (RESOLVED)

1. **Should `export` follow the state file too?** D-06 names only `apply`, `check` and `who-can-open`. Recommendation: no (keeps per-file graphs and determinism); allow `--data output/state`.
   - RESOLVED: no. `export` reads the seed data unless `--data` is given (01-01 Task 1; 01-03 changes the default only for `check`, `who-can-open` and `apply`).
2. **Is `--overlay` acceptable as a new option?** Plan 001's CLI line does not have it, but without it lessons 2, 3 and 7 cannot be run from the CLI. Recommendation: add it and record it in Plan 001.
   - RESOLVED: yes. 01-03 Task 2 adds it; 01-05 Task 2 records it in Plan 001.
3. **Which guest IRI should `who-can-open` print?** Recommendation: the key's original `issuedTo`.
   - RESOLVED: the key's original `iot:issuedTo` (01-03 Task 1).
4. **Visual layout of the real export** has not been looked at (loader acceptance was tried only with an empty document). Plan an early manual load after the first export, before lessons 1 and 7 and the screenshots.
   - RESOLVED: covered by the human check in 01-01 Task 3, which loads the real export in the visualizer.

## Sources

### Primary (HIGH)
- This repository: `src/`, `ontology/`, `data/`, `shapes/`, `queries/`, `events/`, `tests/`, `scripts/`, `pyproject.toml`, Plan 001, `.planning/codebase/CONCERNS.md`
- Visualizer at 76f39d7: `src/ingest/loader.ts`, `src/model/ontologyGraph.ts`, `src/ingest/hospitalitySample.ts`, `src/ui/VisualizerShell.tsx`, `package.json`, `vite.config.ts`
- Probes run this session: verify baseline, scale timings, merged-query result, Vite loader script

### Secondary (MEDIUM)
- https://python-jsonschema.readthedocs.io/en/stable/validate/ (format checking is off by default)

## Metadata
**Confidence:** Standard stack HIGH (existing), MEDIUM for the dev validator. Architecture MEDIUM (export mapping, overlay and lesson layout are proposals). Pitfalls HIGH (mostly reproduced or read from source).

**Valid until:** 2027-01-13, or until the visualizer pin changes.

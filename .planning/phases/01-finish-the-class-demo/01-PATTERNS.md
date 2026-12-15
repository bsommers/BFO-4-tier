# Phase 1: Finish the Class Demo - Pattern Map

**Mapped:** 2026-12-14
**Files analyzed:** 27 new/modified files or file groups
**Analogs found:** 23 / 27

All analog paths are git-tracked.

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match |
|---|---|---|---|---|
| `src/ontology4tier/model.py` | utility | file-I/O | `src/ontology4tier/cli.py` `load_model`, `loader.py` | role-match |
| `src/ontology4tier/export.py` | service | transform | `src/ontology4tier/identity.py`, `events.py` (`to_turtle`) | partial |
| `src/ontology4tier/loader.py` (split into parts + merge) | utility | file-I/O | itself | exact |
| `src/ontology4tier/cli.py` (`export`, `who-can-open`, `--fresh`, `--overlay`) | controller | request-response | itself (`run_check`, `run_apply`) | exact |
| `src/ontology4tier/access.py` (merge) | service | request-response | `src/ontology4tier/rules.py` | exact |
| `schemas/scene-1.0.0.schema.json` | config | transform | none | none |
| `pyproject.toml` (`jsonschema` dev) | config | - | itself | exact |
| `data/*.ttl` (comment only, D-07) | config | - | `data/hotel-ops.ttl` header | exact |
| `tests/conftest.py` (state isolation) | test | file-I/O | `tests/torture/test_cli.py` fixtures | partial |
| `tests/unit/test_export.py` | test | transform | `tests/unit/test_tiers.py` | role-match |
| `tests/integration/test_export_scene.py` | test | transform | `tests/torture/test_cli.py` (subprocess) | role-match |
| `tests/system/test_export_loader.py` | test | request-response | `tests/torture/test_cli.py::test_installed_command` | role-match |
| `tests/system/load_scene.mjs` | utility | file-I/O | `scripts/capture-visualizer.mjs` (RESEARCH Code Example 1) | partial |
| `tests/system/test_lessons.py` | test | batch | `tests/unit/test_pages.py` (load by path) | role-match |
| `tests/stress/test_scale.py` | test | batch | `tests/unit/test_isolation.py` | partial |
| `tests/unit/test_access.py`, `tests/torture/test_cli.py`, `tests/system/test_events.py` (extend) | test | request-response | themselves | exact |
| `docs/class/README.md`, `01-*.md` .. `07-*.md` | doc | - | `docs/usermanual/*.md` | role-match |
| `docs/class/conftest.py` | test | file-I/O | `tests/torture/test_cli.py` `data` fixture | role-match |
| `docs/class/test_lesson_01..07.py` | test | request-response | `tests/unit/test_access.py`, `test_isolation.py`, `test_tiers.py` | exact |
| `docs/class/exercises/NN/{start,solution}/{ontology,data}/*.ttl` | model | file-I/O | `ontology/tier3-*.ttl`, `data/*.ttl` | exact |
| `docs/class/exercises/01/**/answers.json` | config | file-I/O | `events/check-out-8841.json` | partial |
| `articles/` new article "Why four tiers in a hotel" + `docs/articles/` copy | doc | - | `articles/tracing-a-release-through-a-knowledge-graph.md` | exact |
| `scripts/make_pages.py` (`ARTICLES`, `CATALOG`) | config | transform | itself | exact |
| `scripts/capture-visualizer.mjs` (or sibling script for article shots) | utility | file-I/O | itself | exact |
| `docs/assets/article/*.webp` | asset | - | none | none |
| `.gitignore` (`/node_modules/`) | config | - | itself | exact |
| `README.md`, `docs/running.md`, `docs/how-to.md`, `docs/usermanual/03,07`, `output/README.md`, `CHANGELOG.md`, Plan 001 (`--overlay`) | doc | - | themselves | exact |

## Pattern Assignments

### `src/ontology4tier/cli.py` and `model.py`

**Module docstring states exit codes** (`cli.py` line 1). Path constant: `ROOT = Path(__file__).parents[2]` (line 15).

**Model loading, to move into `model.py`** (lines 25-31):
```python
def load_model(data: Path) -> tuple[Graph, Graph]:
    """The four tiers as one graph, and the ontology (tiers 1-3) alone."""
    instances = sorted(data.glob("*.ttl"))
    if not instances:
        raise ValueError(f"no .ttl files in {data}")
    schema = sorted((ROOT / "ontology").glob("*.ttl"))
    return load(schema + instances), load(schema)
```
`run_apply` calls this and subtracts `schema` from the result (lines 67-69); overlay ontology files must be in `schema`, or they end up in `state.ttl`.

**Command function: parse, load, act, return an int** (lines 40-47):
```python
def run_check(at: str, data: Path) -> int:
    when = parse_time(at)
    graph, _ = load_model(data)
    findings = check(graph, when)
    report(findings, graph)
    if not findings:
        print("no findings")
    return 1 if findings else 0
```
`who-can-open` prints IRIs with `term.n3(graph.namespace_manager)`, as `report` does (lines 34-37).

**Subparser registration** (lines 83-91):
```python
checking = commands.add_parser("check", help="check the rules at a time")
checking.add_argument("--at", required=True, help="time with a timezone")
checking.add_argument("--data", type=Path, default=ROOT / "data", help="instance directory")
```

**Dispatch and error handling** (lines 96-103). Dispatch currently falls through to `run_check`; new commands need explicit branches.
```python
try:
    if args.command == "apply":
        return run_apply(args.event, args.data, args.out)
    return run_check(args.at, args.data)
# Anything unexpected must be 2: Python's own exit status for a traceback is 1.
except Exception as error:  # noqa: BLE001
    print(f"error: {error}", file=sys.stderr)
    return 2
```
Command functions raise `ValueError`; they do not print errors or call `sys.exit`.

**Atomic output write** (lines 71-74), also for `export`:
```python
out.mkdir(parents=True, exist_ok=True)
partial = out / "state.ttl.tmp"
partial.write_text(text, encoding="utf-8")
os.replace(partial, target)
```

**Name validation** for the `ROOM` argument: reuse `NAME.fullmatch` from `events.py` (lines 53-55).

### `src/ontology4tier/loader.py` (parts split)

Lines 143-182. `load` already builds `parts: list[tuple[Path, Graph]]` (parse and size limit, 144-155), validates literals (157-160), merges with prefix binding (162-166) and rejects unknown terms (168-181). Extract so that `export` gets `parts` after all validation; keep `load()`'s signature. Errors are `LoadError(path.name, reason)`, file name only.

### `src/ontology4tier/export.py`

Pure library function, graph(s) in, data out, no printing (the convention in `identity.py`, `rules.py`, `events.py`).

**Module constants** (`rules.py` lines 8-12, 58-63):
```python
from rdflib import RDF, XSD, Graph, Literal, Namespace, URIRef
from ontology4tier.loader import literal_problem

SHAPES = Path(__file__).parents[2] / "shapes" / "hotel.shacl.ttl"
SH = Namespace("http://www.w3.org/ns/shacl#")
```

**Sorted iteration and sorted return**: `identity.py` line 27 `for record, number in sorted(graph.subject_objects(LOYALTY))`; `rules.py` line 99 `return sorted(findings)`.

**Verify output before returning it** (`events.py` lines 83-88):
```python
def to_turtle(graph: Graph) -> str:
    """Turtle that reads back as the same graph, or ValueError."""
    text = graph.serialize(format="turtle")
    if set(Graph().parse(data=text, format="turtle")) != set(graph):
        raise ValueError("the result cannot be written as Turtle without changing it")
    return text
```

**Shapes input** (`shapes/hotel.shacl.ttl` lines 26-31): named `rules:R<n>-<what>`, `sh:targetClass` on only some; messages sit on the node shape or its property/sparql shape. Many shapes have only `sh:targetSubjectsOf`.

### `src/ontology4tier/access.py`

Current body (lines 25-33):
```python
if at.utcoffset() is None:
    raise ValueError("time needs a timezone")
if (room, RDF.type, ROOM) not in graph:
    raise ValueError(f"unknown room {room}")
bindings = {"room": room, "at": Literal(at.isoformat(), datatype=XSD.dateTime)}
rows = graph.query(QUERY.read_text(encoding="utf-8"), initBindings=bindings)
return [Grant(*row) for row in rows]
```
**Merge** as `rules.py` line 68 does (`facts = merge_guests(graph)`), importing from `ontology4tier.identity`. Report the key's original `iot:issuedTo` (RESEARCH Code Example 2; `canonical(graph)` is `identity.py` lines 7-24). Keep the result sorted: `queries/who_can_open.rq` ends `ORDER BY ?guest ?key ?lock`, which no longer holds after mapping back.

### Tests

**Header**: one-line docstring with the matrix id, e.g. `"""T05: a key opens its room during ..."""`.

**Constants and graph fixture** (`tests/unit/test_access.py` lines 12-18, 25-27):
```python
ROOT = Path(__file__).parents[2]
PATHS = sorted((ROOT / "ontology").glob("*.ttl")) + sorted((ROOT / "data").glob("*.ttl"))
DATA = Namespace("https://example.org/o4t/data#")

@pytest.fixture
def graph():
    return load(PATHS)
```

**CLI tests** (`tests/torture/test_cli.py` lines 15-17, 31-33): call `main([...])` in process, assert the code and exact stdout through `capsys`.
```python
@pytest.fixture
def data(tmp_path):
    return Path(shutil.copytree(ROOT / "data", tmp_path / "data"))
```

**Subprocess** (lines 95-99), for T12 (add `env=` with `PYTHONHASHSEED`) and T13:
```python
command = shutil.which("o4t")
assert command, "o4t is not installed"
done = subprocess.run([command, *args], cwd=tmp_path, capture_output=True, check=False)
assert done.returncode == code
```
Lines 85-93 have cases with no `--data`; they need `--fresh` under D-06. `tests/system/test_events.py` line 93 also runs `apply` with no `--data`.

**Import a file by path** (`tests/unit/test_pages.py` lines 205-209), for `test_lessons.py`:
```python
spec = importlib.util.spec_from_file_location("pages", ROOT / "scripts/make_pages.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
```

**Verify discovery** (`scripts/verify.sh`, `all_stages`): `tests/<tier>/test_*.py` is picked up automatically, so the new system and stress files need no script edit. `tests/conftest.py` is new; none exists today.

### Lesson checkers (`docs/class/test_lesson_NN.py`)

Copy assertion bodies from these:

| Lesson | Source |
|---|---|
| 1, 2 | `tests/unit/test_tiers.py` lines 29-30, 49-54 (`graph.transitive_objects(cls, RDFS.subClassOf)`) |
| 3 | same, plus `upward_references` lines 33-46 |
| 4 | `tests/unit/test_access.py` (`Grant`, `who_can_open`) |
| 5 | `tests/unit/test_isolation.py` lines 107-122 (`graph.add`, then `check(graph, AT)`) |
| 6 | `tests/system/test_events.py` lines 47-59 (key inactive, temporary data gone) |
| 7 | `tests/unit/test_tiers.py` lines 49-70 |

Temporary data assertion (`test_events.py` lines 52-53):
```python
for item in (DATA.PaymentToken_8841, DATA.IDScan_8841):
    assert (item, None, None) not in after and (None, None, item) not in after
```

### Lesson Turtle files

**Ontology header** (`ontology/tier3-iot-security.ttl` lines 1-18), the form for the lesson 7 spa file:
```turtle
# Tier 3: smart building devices, mobile keys and network segmentation.
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix obo: <http://purl.obolibrary.org/obo/> .
@prefix mid: <https://example.org/o4t/mid#> .

<https://example.org/o4t/tier3-iot-security> a owl:Ontology ;
    owl:imports <https://example.org/o4t/tier2-middle> .

iot:SmartLock a owl:Class ;
    rdfs:label "smart lock" ;
    rdfs:subClassOf mid:IoTDevice .
```
**Data files** (`data/hotel-ops.ttl` lines 1-18) start with `# Tier 4: ... All people, rooms and numbers are invented.`, then prefixes, an `owl:Ontology` subject with imports, and `data:` instances.

### Lesson Markdown

`docs/usermanual/03-the-sample-stay.md`: `# Title`, a navigation line `[← Manual](README.md) · [Project README](../../README.md)`, short prose, tables, fenced `uv run o4t ...` commands, relative links. Line "`uv run o4t apply events/check-out-8841.json --data output/state`" is one of the chains D-06 makes unnecessary.

### Article and `scripts/make_pages.py`

Article shape (`articles/tracing-a-release-through-a-knowledge-graph.md`): H1, short framing paragraph stating what the data is and that it is invented, numbered `##` questions, image links as `../docs/...`, query then `text` output.

Register it (`make_pages.py` lines 71-76):
```python
ARTICLES = [
    ("what-is-a-4-tier-ontology.md", "What is a 4-tier ontology?"),
    ...
]
```
`CATALOG` tuples are `(category, name, description, document)` (lines 19-35), e.g.
```python
("command", "o4t apply EVENT.json", "check a guest in or out, or refuse", "running.md"),
```
Then run `python3 scripts/make_pages.py`, which regenerates `docs/index.html` and `docs/articles/` (lines 219-226). `tests/unit/test_pages.py` enforces both.

### Screenshot script

`scripts/capture-visualizer.mjs`: `VISUALIZER_URL` and `CHROME` env vars (lines 12, 16), `shoot(name, {...})` (lines 26-51), ImageMagick conversion to 1920px WebP (line 49). Article shots go to `docs/assets/article/`, since `test_pages.py` lines 239-247 tie everything in `docs/assets/screenshots/` to `SHOTS`. Note line 14 uses `tmpdir()`; set `TMPDIR` to an on-disk location when running.

## Shared Patterns

| Concern | Source | Apply to |
|---|---|---|
| Exit codes 0/1/2 and the single catch-all | `cli.py` lines 96-103 | `export`, `who-can-open` |
| Timezone required (`parse_time`) | `cli.py` lines 18-22 | `who-can-open --at`, lesson checkers |
| All input through `load()` (size, literal, unknown-term checks) | `loader.py` lines 143-182 | state, overlay, export, lessons |
| Never mutate the input graph; return a new one with prefixes bound | `events.py` lines 97-100, `identity.py` lines 39-45 | export, access |
| No silent pass: raise when nothing can be checked | `rules.py` lines 76-80, 88-100 | export limits, lesson checkers |
| Bounded `json.loads`, type checks, duplicate keys rejected | `events.py` lines 44-80 | lesson 1 `answers.json` |
| Ruff line length 100 | `pyproject.toml` | all Python |

## No Analog Found

| File | Reason / use instead |
|---|---|
| `schemas/scene-1.0.0.schema.json` | No JSON Schema in repo; use RESEARCH Pattern 2 |
| Scene mapping logic in `export.py` | No graph-to-JSON transform exists; use RESEARCH Pattern 1 |
| `tests/system/load_scene.mjs` (Vite SSR part) | Use RESEARCH Code Example 1 |
| `docs/assets/article/*.webp` | Generated assets |

## Metadata

**Search scope:** `src/`, `tests/`, `scripts/`, `ontology/`, `data/`, `shapes/`, `queries/`, `events/`, `docs/usermanual/`, `articles/`

---
last_mapped_commit: 8fc789b639e106d31e09abf6fe0a5d8b5d2447ad
last_mapped_at: 2026-12-13
---
# Testing Patterns

**Analysis Date:** 2026-12-13

## Test Framework

**Runner:**
- pytest `>=8` (dev dependency in `pyproject.toml` under `[dependency-groups] dev`)
- Config: `[tool.pytest.ini_options]` in `pyproject.toml`
  - `testpaths = ["tests"]`
  - `addopts = "--import-mode=importlib"`

**Assertion Library:**
- Plain `assert` statements (pytest rewriting). No assertion helper library.
- `pytest.raises` is used for error cases where present.

**Other test tooling:**
- `pytest.mark.parametrize` with `ids=[...]` for boundary tables (see `tests/integration/test_rules.py`, `tests/unit/test_access.py`).
- `pytest.fixture` for graph loading and temporary data copies.
- `tmp_path` and `capsys` for CLI tests (`tests/torture/test_cli.py`).

**Site tests (TypeScript side):**
- `site-src/smoke.mjs`, run with `npm run smoke` in `site-src/`. It uses `playwright-core` (`site-src/package.json`) against an installed Chrome. It is not a pytest test.

**Run Commands:**

```bash
uv run pytest -q -rs tests/unit                 # Unit tests
uv run pytest -q -rs tests/integration          # Integration tests
uv run pytest -q -rs tests/unit -k PATTERN      # Select by name
uv run ruff check .                             # Lint
scripts/verify.sh --quick                       # Fast gate: lint, smoke, unit
scripts/verify.sh                               # Every stage
scripts/verify.sh --tier unit,integration       # Comma-separated tiers
scripts/verify.sh --only unit:test_access       # Single stage
scripts/verify.sh --match half_open             # Filter by test name (combine with --only or --tier)
scripts/verify.sh --failed                      # Re-run stages that failed last time
scripts/verify.sh --list                        # Stage and tier inventory
scripts/verify.sh --status                      # Last one-line result, no run
scripts/verify.sh --report                      # Markdown report from last run
```

No coverage tool is configured. There is no `pytest-cov` dependency and no coverage command in `scripts/verify.sh`.

## scripts/verify.sh

`scripts/verify.sh` is the single entry point for verification. It is documented in `docs/running.md` and `README.md`.

**Stages and tiers:**
- Tiers, in order: `lint`, `smoke`, `unit`, `integration`, `system`, `perf`, `stress`, `torture`, `security`.
- A stage is discovered from `tests/<tier>/test_*.py` (also `*_test.py`, `*.bats`, and so on). Each file becomes one stage named `<tier>:<basename>`, for example `unit:test_access`.
- A `lint` stage always runs (`uv run ruff check .`).
- The `--quick` mode runs tiers `lint,smoke,unit`.
- The `security` tier is in the tier list but has no directory yet (`tests/security/` does not exist). It contributes no stages.
- `perf/`, `stress/`, and `system/` vary: `tests/system/test_events.py` exists; `tests/perf/`, `tests/stress/`, and `tests/torture/` directories contain only placeholders or the torture file. Check `scripts/verify.sh --list` for the current inventory.
- A top-level `tests/test_*.py` file would be a stage in the `integration` tier. None currently exist.

**Result tree (`target/verify/`):**
- `STATUS`: `PASS` or `FAIL`. Read this first.
- `summary.tsv`: `stage<TAB>tier<TAB>PASS|FAIL<TAB>secs`.
- `report.md`: human-readable hierarchical report.
- `junit.xml`: JUnit XML summary for CI.
- `<stage>/status`, `<stage>/fail.txt` (compact failure excerpt, at most 40 lines), `<stage>/log` (full output). `:` in a stage name is written as `_` in the directory name.

**Exit codes:** `0` all pass, `1` any stage failed, `2` usage error (`scripts/verify.sh` prints the header comment on an unknown flag).

**Interpreter:** `PYTHON` is honoured only to find a host interpreter; the stages run through `uv run`.

**Output discipline:** The script prints one line (`PASS 14/14 12s` or `FAIL 1/14: unit:test_access -> target/verify/<stage>/fail.txt`). Read `fail.txt` before `log`.

**Build artifacts:** `target/` is git-ignored (`.gitignore`). Do not commit `target/verify/`.

## Test File Organization

**Location:** All tests are in top-level `tests/`, separated by tier. Source is in `src/` and is not co-located with tests.

**Tiers and current files:**

| Tier | Path | Files | Purpose |
|------|------|-------|---------|
| smoke | `tests/smoke/` | `test_import.py` | Package imports |
| unit | `tests/unit/` | `test_access.py`, `test_events.py`, `test_graphics.py`, `test_identity.py`, `test_isolation.py`, `test_loader.py`, `test_pages.py`, `test_tiers.py`, `test_version.py`, `test_vocabulary.py` | Single module or single claim |
| integration | `tests/integration/` | `test_events.py`, `test_rules.py` | Multiple modules, real seed data |
| system | `tests/system/` | `test_events.py` | End-to-end through the event pipeline |
| torture | `tests/torture/` | `test_cli.py` | Bad input, exit codes, command-line edge cases |
| perf, stress | `tests/perf/`, `tests/stress/` | `.gitkeep` only | Reserved |
| security | not present | none | Reserved in `verify.sh` |
| fixtures | `tests/fixtures/` | `.gitkeep` only | Reserved for shared fixture files |

**Naming:**
- Test files: `test_<subject>.py`. Use the subject name, not `test_<module>_extra.py`.
- Test functions: `test_<behaviour_in_words>`, for example `test_half_open_stay`, `test_violation_exits_1`, `test_indirect_route_to_the_pos_vlan`.
- Parametrize IDs are short and hyphenated: `ids=["before-check-in", "at-check-in", "before-end", "at-end"]`.

**Module docstring requirement:** Each test module starts with a one-line docstring naming the requirement ID it covers, for example `"""T03 and T04: the seed data passes during the stay; each broken fixture gives its finding."""` (`tests/integration/test_rules.py`). Keep this pattern for new files.

**Structure:**

```
tests/
  smoke/        # import sanity
  unit/         # one module or claim
  integration/  # several modules, real data
  system/       # end-to-end pipeline
  torture/      # bad input, exit codes
  perf/         # reserved (only .gitkeep)
  stress/       # reserved (only .gitkeep)
  fixtures/     # reserved (only .gitkeep)
```

## Test Structure

**Module setup pattern (repeated in `tests/unit/test_access.py`, `tests/integration/test_rules.py`, `tests/unit/test_isolation.py`):**

```python
ROOT = Path(__file__).parents[2]
PATHS = sorted((ROOT / "ontology").glob("*.ttl")) + sorted((ROOT / "data").glob("*.ttl"))
DATA = Namespace("https://example.org/o4t/data#")
HOSP = Namespace("https://example.org/o4t/hosp#")
IOT = Namespace("https://example.org/o4t/iot#")
MID = Namespace("https://example.org/o4t/mid#")
```

**Fixture pattern (`tests/integration/test_rules.py`):**

```python
@pytest.fixture
def graph():
    return load(PATHS)
```

Every test gets a fresh graph. Mutations in one test cannot leak into another.

**Helper pattern:** Small helpers build the scenario, then the test asserts. Examples from `tests/integration/test_rules.py`:

```python
def check_out(graph, time="2026-11-25T09:30:00Z"):
    event = DATA.CheckOut_8841
    graph.add((event, RDF.type, HOSP.CheckOutEvent))
    graph.add((event, HOSP.settlesReservation, DATA.res_8841))
    if time is not None:
        graph.add((event, MID.occurredAt, when(time)))
```

**Patterns:**
- Setup: build a graph from `load(PATHS)`, then add or remove triples with rdflib, then call the function under test.
- Teardown: none. Use `tmp_path` or `shutil.copytree` for anything that writes to disk (`tests/torture/test_cli.py` copies `data/` into `tmp_path`).
- Assertion: compare to literal expected values. Example: `assert who_can_open(graph, DATA.Room_204, at) == expected`.
- Purity check: assert that inputs are unchanged, for example `before = set(graph)` then `assert set(graph) == before`.

## Mocking

**Framework:** None. No `unittest.mock`, `pytest-mock`, or `monkeypatch` usage was found. The project tests real rdflib graphs and real files.

**Approach:** Fixtures are data, not mocks. To simulate a broken world, the test edits a real copy of the seed data.

**Pattern (`tests/torture/test_cli.py`):**

```python
def edit(data, name, old, new):
    path = data / name
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
```

The `assert old in text` guard makes a stale fixture fail loudly instead of passing vacuously.

**Injecting a violation (`tests/unit/test_isolation.py`):** Add triples directly to the graph, then check the rule:

```python
graph.add((DATA.Guest_VLAN_204, IOT.routesTo, DATA.hop))
```

**What to Mock:**
- Nothing in the Python package so far. Prefer real graphs.
- If a future test needs the clock, pass `at` as a parameter. The library already takes time as an argument (`who_can_open(graph, room, at)`, `check(graph, at)`), so no clock patching is needed.

**What NOT to Mock:**
- rdflib `Graph` and SPARQL evaluation. Tests must run the real query in `queries/`.
- The ontology and seed data under `ontology/` and `data/`. These are the test subject.
- File system I/O for the loader. Use `tmp_path`.
- pyshacl validation.

## Fixtures and Test Data

**Seed data (the test oracle):**
- `data/hotel-ops.ttl`, `data/security-network.ttl`, `data/smart-building.ttl` are the instance graph used by almost every integration test.
- `ontology/tier1-bfo.ttl`, `ontology/tier2-middle.ttl`, `ontology/tier3-hospitality.ttl`, `ontology/tier3-iot-security.ttl`, `ontology/tier3-vocabulary.ttl` are the schema.
- Tests assume the seed data is clean at the reference time `2026-11-25T12:00:00Z` (`DURING` in `tests/integration/test_rules.py`). If you change the seed data, check that this still holds.

**Event fixtures:**
- `events/check-in-206.json`, `events/check-in-8841.json`, `events/check-in-8850.json`, `events/check-out-8841.json`.
- Events are JSON objects with a `type` (`check_in` or `check_out`) and exactly the fields listed in `FIELDS` in `src/ontology4tier/events.py`. Extra or missing fields are rejected.

**Factories:** None. Scenarios are built inline with `graph.add` and small helper functions.

**Location:**
- Shared data: `data/`, `events/`, `ontology/`. The `tests/fixtures/` directory exists but holds only `.gitkeep`.
- Inline fixtures: `@pytest.fixture` functions at the top of each test module.

**Namespaces in tests:** Copy the namespace constants from an existing test module rather than inventing new ones. They must match the bases in `src/ontology4tier/events.py`.

## Coverage

**Requirements:** None enforced. No coverage threshold appears in `pyproject.toml` or `scripts/verify.sh`.

**View Coverage:** Not configured. To measure coverage, install `pytest-cov` ad hoc and run `uv run pytest --cov=ontology4tier tests`. Do not add it as a dependency without a plan.

## Test Types

**Smoke (`tests/smoke/`):** Package import only. Runs in `--quick`.

**Unit (`tests/unit/`):** One function or claim per file. Covers `access`, `events`, `identity`, `loader`, `isolation` (IoT VLAN rules), `tiers`, `vocabulary`, `graphics` (`scripts/render-graphics.py`), `pages` (`scripts/make_pages.py` and `docs/index.html`), and `version` (`pyproject.toml` consistency).

**Integration (`tests/integration/`):** Multiple modules against the real seed data. `test_rules.py` runs every rule (R1 to R3) against the seed graph and against broken variants. `test_events.py` runs event application over the graph.

**System (`tests/system/`):** End-to-end event flow through the CLI and file system.

**Torture (`tests/torture/test_cli.py`):** Command-line contract. Exit code `0` for clean data, `1` for violations, `2` for bad input. Stdout format is `R<n> <focus>: <message>`. Bad times, empty data directories, and malformed input are covered here.

**Perf, stress, security:** Reserved in `verify.sh`. No tests exist yet.

**E2E tests:** Not used at the Python level. The site has a headless browser smoke test in `site-src/smoke.mjs`, which is run with `npm run smoke`, not through `verify.sh`.

## Common Patterns

**Parametrized boundary tests (`tests/integration/test_rules.py`, `tests/unit/test_access.py`):**

```python
@pytest.mark.parametrize(
    "at, expected",
    [(CHECK_IN - SECOND, []), (CHECK_IN, [JANE]), (ENDS_AT - SECOND, [JANE]), (ENDS_AT, [])],
    ids=["before-check-in", "at-check-in", "before-end", "at-end"],
)
def test_half_open_stay(graph, at, expected):
    assert who_can_open(graph, DATA.Room_204, at) == expected
```

Test both sides of every half-open interval: one second before the boundary and exactly at the boundary. The `SECOND = timedelta(seconds=1)` constant is the step.

**Async testing:** Not applicable. The Python package is synchronous.

**Error testing (`tests/unit/test_access.py`, `tests/torture/test_cli.py`):**
- For library functions, assert the raised exception type and message fragment.
- For the CLI, call `main([...])` directly and assert the return code and `capsys.readouterr().out`. Do not spawn a subprocess.
- Use `subprocess` only where the entry point itself matters (the `o4t` script).

**Violation testing:** Each rule has a test that breaks one fact and expects exactly one finding with the expected rule ID:

```python
findings = check(graph, AT)
routes = [f for f in findings if f.focus == DATA.Guest_VLAN_204]
assert [f.rule for f in routes] == ["R3"]
```

Filter findings by focus before asserting, so unrelated seed-data findings do not break the test.

**Idempotence and replay:** Event tests assert that replaying a check-in or check-out changes nothing (T07 in `tests/system/test_events.py`).

**Determinism:** Times are fixed ISO-8601 strings with `Z` or an explicit offset. Never use `datetime.now()` in a test.

## Running Tests Locally

1. Install dependencies with `uv sync` (uses `uv.lock`).
2. Run `scripts/verify.sh --quick` for the fast gate.
3. Run `scripts/verify.sh` before a commit that changes `ontology/`, `data/`, `queries/`, `shapes/`, `events/`, or `src/`.
4. For the site, run `npm ci && npm run typecheck && npm run build && npm run smoke` in `site-src/`. Build output in `docs/assets/` is generated and committed.
5. After editing `scripts/make_pages.py`, regenerate `docs/index.html` with `python3 scripts/make_pages.py`. `tests/unit/test_pages.py` fails when the committed page is stale.

## Known Gaps

- No `tests/security/` tier yet, although `scripts/verify.sh` lists `security`.
- `tests/perf/` and `tests/stress/` are empty.
- No coverage measurement.
- No test runs the `site-src/md-viewer.ts` bundle except through the headless smoke script, which is not part of `verify.sh`.

---

*Testing analysis: 2026-12-13*

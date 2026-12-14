---
last_mapped_commit: 8fc789b639e106d31e09abf6fe0a5d8b5d2447ad
last_mapped_at: 2026-12-13
---
# Coding Conventions

**Analysis Date:** 2026-12-13

## Scope

The Python package is `src/ontology4tier/`. Supporting Python lives in `scripts/` (`scripts/make_brand.py`, `scripts/make_pages.py`, `scripts/render-graphics.py`). Node/TypeScript lives in `site-src/` (`site-src/build.mjs`, `site-src/md-viewer.ts`, `site-src/smoke.mjs`). Shell is `scripts/verify.sh`. Data and rules are Turtle and SPARQL in `ontology/`, `data/`, `shapes/`, `queries/`, and `events/`.

## Naming Patterns

**Python files and modules:**
- Lowercase, single-word module names: `src/ontology4tier/access.py`, `events.py`, `loader.py`, `rules.py`, `identity.py`, `cli.py`.
- Test files are `test_<topic>.py` under `tests/<tier>/` (for example `tests/unit/test_access.py`, `tests/torture/test_cli.py`).
- Scripts in `scripts/` mix snake_case (`scripts/make_pages.py`, `scripts/make_brand.py`) and kebab-case (`scripts/render-graphics.py`, `scripts/capture-visualizer.mjs`). New Python scripts should use snake_case, since it is importable by tests (`tests/unit/test_pages.py` loads `scripts/make_pages.py` by path).
- Ontology/data files are kebab-case or lowercase with a tier prefix: `ontology/tier1-bfo.ttl`, `ontology/tier3-iot-security.ttl`, `data/hotel-ops.ttl`. Event fixtures are `events/check-in-<reservation>.json`.
- Docs under `docs/` use kebab-case: `docs/identity-and-access.md`, `docs/usermanual/02-the-four-tiers.md`.

**Functions:**
- `snake_case`, verb-first for actions: `who_can_open` (`src/ontology4tier/access.py`), `merge_guests` (`src/ontology4tier/identity.py`), `read_event`, `to_turtle`, `apply` (`src/ontology4tier/events.py`), `check` (`src/ontology4tier/rules.py`), `load` (`src/ontology4tier/loader.py`).
- Private helpers are prefixed with an underscore: `_refuse` in `src/ontology4tier/events.py`.
- CLI handlers are `run_<command>`: `run_check`, `run_apply` in `src/ontology4tier/cli.py`.
- Parsers are `parse_<thing>`: `parse_time` in `src/ontology4tier/cli.py`.

**Variables:** `snake_case`. Module-level constants are `UPPER_SNAKE_CASE`: `MAX_BYTES`, `QUERY`, `ROOM`, `NAME`, `FIELDS`, `OWN_NAMESPACES` (`src/ontology4tier/loader.py`). RDF namespaces are module constants named after their short prefix: `DATA`, `HOSP`, `IOT`, `MID` (`src/ontology4tier/events.py`, and repeated in every test).

**Types and classes:**
- `PascalCase` classes. Small immutable records use `typing.NamedTuple`: `Grant` (`src/ontology4tier/access.py`), `Event` (`src/ontology4tier/events.py`).
- Exceptions end in `Error` or name the condition: `LoadError(ValueError)` (`src/ontology4tier/loader.py`), `RuleViolation(Exception)` (`src/ontology4tier/events.py`).

**RDF terms in code:** Use the project namespaces, never string literals of IRIs. Namespace bases are `https://example.org/o4t/{data,hosp,iot,mid}#` and BFO is `http://purl.obolibrary.org/obo/BFO_`. Local instance names follow `Room_204`, `Door_Lock_204`, `guest_jane_doe`, `res_8841`, `CheckOut_8841`.

## Code Style

**Python formatting and linting:**
- Tool: Ruff (`[tool.ruff]` in `pyproject.toml`). Run with `uv run ruff check .`.
- Line length: 100 (`pyproject.toml`, `line-length = 100`).
- Excluded from lint: `output`, `articles`, `spec` (`extend-exclude` in `pyproject.toml`).
- No `select` list is configured, so Ruff runs its default rule set. Several source lines carry `# noqa` comments for rules that are not enabled by default: `# noqa: BLE001` in `src/ontology4tier/cli.py`, `# noqa: TRY004` in `src/ontology4tier/events.py`. Treat these as documentation of intent. If you enable those rules, the comments become load-bearing; if you do not, they are inert.
- Use double quotes, trailing commas in multi-line literals, and f-strings for messages. Keep lines at or under 100 characters.

**Python typing:**
- Annotate public function signatures: `def who_can_open(graph: Graph, room: URIRef, at: datetime) -> list[Grant]` (`src/ontology4tier/access.py`).
- Use PEP 604 unions and built-in generics: `str | None`, `list[Finding]`, `tuple[Graph, Graph]`. The project requires Python 3.12 or later (`requires-python = ">=3.12"`).
- Tests do not need annotations.

**TypeScript:**
- `strict: true` in `site-src/tsconfig.json`, target `ES2022`, module `ESNext`, `moduleResolution: "Bundler"`.
- Check types with `npm run typecheck` in `site-src/` (`tsc --noEmit -p .`). The tsconfig `include` covers only `md-viewer.ts`.
- Build with `npm run build` (esbuild, see `site-src/build.mjs`). Output goes to `docs/assets/` and is generated. Do not hand-edit it.
- The `smoke` script (`site-src/smoke.mjs`) runs a headless browser check against the built site. It requires `playwright-core` and an installed Chrome.

**Shell:** `scripts/verify.sh` starts with `set -uo pipefail` and resolves the repo root with `cd "$(dirname "$0")/.."`. Use the same header for new scripts.

## Import Organization

**Order (observed in `src/ontology4tier/access.py` and `events.py`):**
1. Standard library (`datetime`, `pathlib`, `typing`, `re`, `json`).
2. Third-party (`rdflib`, `pyshacl`, `pytest`).
3. First-party (`ontology4tier.identity`, `ontology4tier.rules`).

Separate groups with one blank line. Imports are absolute (`from ontology4tier.loader import load`), not relative.

**Path handling:** Resolve repo-relative paths from the module or test file with `Path(__file__).parents[N]`, as in `src/ontology4tier/access.py` (`QUERY = Path(__file__).parents[2] / "queries" / "who_can_open.rq"`) and in every test (`ROOT = Path(__file__).parents[2]`). Do not use the current working directory.

**Path aliases:** None. The Python package is imported as `ontology4tier`, installed through Hatchling (`[build-system]` in `pyproject.toml`). The TypeScript side imports from relative paths only.

## Error Handling

**Strategy:** Fail early with a specific message. Reject bad input before any graph is changed, and return the outcome rather than a partial result.

**Patterns:**
- Validation raises `ValueError` with a message that names the offending value: `raise ValueError(f"unknown room {room}")` (`src/ontology4tier/access.py`), `raise ValueError(f"time needs a timezone, for example 2026-11-25T12:00:00Z: {text}")` (`src/ontology4tier/cli.py`).
- Domain refusals use a dedicated exception that carries structured findings: `RuleViolation(findings)` in `src/ontology4tier/events.py`. Business rules R1, R2, R3 raise through the `_refuse("R2", reservation, "...")` helper.
- File loading wraps failures in `LoadError(file, reason)` so the message always names the file (`src/ontology4tier/loader.py`). Loading never returns a partial graph.
- Size and shape limits are enforced before parsing: `MAX_BYTES` in `src/ontology4tier/loader.py` (10 MiB) and `src/ontology4tier/events.py` (64 KiB). `RecursionError` from deeply nested JSON is converted to `ValueError` (`src/ontology4tier/events.py`).
- Event values are checked against `NAME = re.compile(r"[A-Za-z0-9_]{1,64}")` before they become IRIs or appear in SPARQL. Never interpolate raw event text into Turtle or SPARQL.
- Times must carry a timezone. Check `value.utcoffset() is None` and reject naive datetimes. This is repeated in `src/ontology4tier/access.py`, `src/ontology4tier/cli.py`, `src/ontology4tier/events.py`, and `src/ontology4tier/loader.py`.

**CLI exit codes (`src/ontology4tier/cli.py`, module docstring):** `0` means clean or applied, `1` means rule violations, `2` means the command could not be carried out. `main()` converts any uncaught `Exception` into `error: <message>` on stderr and returns `2`. Use `SystemExit` only through `argparse`.

## Logging

**Framework:** None. Output is `print` to stdout for results and `print(..., file=sys.stderr)` for errors (`src/ontology4tier/cli.py`).

**Patterns:**
- Command results are one line per finding, in the form `<RULE> <focus>: <message>`, for example `R1 data:Room_205: ...` (asserted in `tests/torture/test_cli.py`). Keep this format stable, since tests parse it.
- A clean run prints exactly `no findings`.
- Do not add a logging dependency to the library. The library modules return values or raise.

## Comments and Docstrings

**When to comment:**
- Module docstrings state purpose in one line and, where useful, the contract: `"""Apply a check-in or check-out event: a new graph with the side effects, or a refusal."""` (`src/ontology4tier/events.py`). The CLI module docstring documents the exit codes.
- Use short comments to explain why a rule exists, not what the code does: `# A time without a zone cannot be compared, and SPARQL would skip it without saying so.` (`src/ontology4tier/loader.py`).
- Tests carry a task-style header that names the test ID: `"""T05: a key opens its room during [check-in, check-out) and [startsAt, endsAt)."""`. The T-numbers (T03, T04, T05, T07, T08, T09, T10) refer to the requirement IDs. Keep that convention in new test modules.

**Docstrings:** Triple-double-quoted, one line for most functions. Multi-line docstrings are rare. The project does not use Sphinx or reST field lists.

## Function Design

**Size:** Functions are short. The largest modules are `src/ontology4tier/events.py` (281 lines) and `src/ontology4tier/cli.py` (107 lines). Split a function when it grows a second responsibility, for example validation separate from graph mutation.

**Parameters:** Pass the `rdflib.Graph` explicitly. Pure functions take a graph and return a new graph or a list. `check` in `src/ontology4tier/rules.py` must not mutate its input. The test `test_seed_data_is_clean_during_the_stay` in `tests/integration/test_rules.py` asserts that.

**Return values:**
- Return `NamedTuple` records for structured results: `Grant`, `Event`, `Finding`.
- Return a new `Graph` for mutations (`apply` in `src/ontology4tier/events.py`). Do not modify the caller's graph.
- Return `list` for query results, materialised before returning.

## Module Design

**Exports:** No `__all__` lists were found. Import names directly from the defining module. `src/ontology4tier/__init__.py` exposes only the package version (`__version__`), which `tests/unit/test_version.py` compares with `pyproject.toml`.

**Barrel files:** Not used. Do not add re-exports to `__init__.py`.

**Module layering:** `identity.py` and `rules.py` are imported by `events.py`. `events.py` and `loader.py` are imported by `cli.py`. Keep `cli.py` as the only module that touches `sys` and `argparse`.

## Data and Query Conventions

- SPARQL lives in `.rq` files under `queries/` (for example `queries/who_can_open.rq`, `queries/tagged.rq`) and is loaded at runtime, not inlined in Python.
- SHACL shapes live in `shapes/hotel.shacl.ttl`.
- Ontology terms reuse BFO (`http://purl.obolibrary.org/obo/BFO_`). Every term in the project namespaces must be described by a loaded file; `src/ontology4tier/loader.py` enforces this through `OWN_NAMESPACES`.

## Commit and Documentation Conventions

- Recent commits use an imperative, sentence-case subject with no trailing period: `Add check-in and check-out events (plan Task 4)`, `Add SKOS data-sensitivity tags`.
- Plans live in `docs/plans/` as numbered files (`docs/plans/001-four-tier-demo.md`).
- `README.md` and `docs/running.md` document the verify commands. If you change commands or flags, update both.

---

*Convention analysis: 2026-12-13*

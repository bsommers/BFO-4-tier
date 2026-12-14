---
last_mapped_commit: 8fc789b639e106d31e09abf6fe0a5d8b5d2447ad
last_mapped_at: 2026-12-13
---
# Codebase Concerns

**Analysis Date:** 2026-12-13

Scope: the whole tracked repository (Python package `src/ontology4tier/`, ontology and data Turtle files, SHACL shapes, SPARQL queries, tests, scripts, and the `site-src/` viewer). Generated and vendored output (`docs/assets/js/`, `docs/assets/css/`, `docs/index.html`, `.venv/`, `target/`, `site-src/node_modules/`) was not reviewed line by line.

Items marked **Verified** were reproduced by running the code against a scratch copy of the sample data. Items marked **Code reading** are established from the source text and have not been executed.

## Blockers for Planned Growth

These are the places where the current code would stop or distort the work listed for the project: more ontology domains, visualizer and ontology-exchange integration, a graph database, W3C/SHACL/Protégé interoperability, a course, a book and articles.

**Placeholder namespace is hard-coded everywhere:**
- The IRI base `https://example.org/o4t/` appears in 29 tracked files outside `docs/assets/`: every ontology file (`ontology/*.ttl`), every data file (`data/*.ttl`), the shapes (`shapes/hotel.shacl.ttl`), the queries (`queries/*.rq`), the code (`src/ontology4tier/events.py` lines 16-19, `identity.py` line 5, `access.py` line 10, `rules.py` line 15, `loader.py` line 11), and the tests.
- Renaming the namespace to a real, owned base means editing all of them at once, and the loader's "unknown term" guard (`loader.py` `OWN_NAMESPACES`) is keyed to the same string. Nothing is dereferenceable at these IRIs, and no copy of the ontology is published under them, so any Protégé or W3C tool that follows `owl:imports` cannot resolve them.
- Fix approach: choose and register a base IRI, move namespace constants into one module (or a `prefixes.toml`), and make the loader take its own-namespace list from configuration rather than a literal.

**Only one shapes file and it is hotel-specific:**
- `src/ontology4tier/rules.py` line 13 loads exactly `shapes/hotel.shacl.ttl`. The rules R1-R4 are named for hotel concepts (room status, reservation, key, check-in, guest VLAN, payment token).
- `src/ontology4tier/rules.py` line 35 refuses to check any graph that has no `hosp:Room`, so smart-building or network-only data cannot be checked at all. **Code reading.**
- A new domain needs a per-domain shapes file, a registry that says which shapes apply, and a rule-name scheme that is not tied to `R<n>` in one file.

**Event handling is hotel and IoT logic written in Python:**
- `src/ontology4tier/events.py` hard-codes the event vocabulary (`FIELDS`: only `check_in` and `check_out`) and the domain behaviour inside `_check_in` and `_check_out`: room status values `"Occupied"` (line 211) and `"Dirty"` (line 255); HVAC `"Comfort"` and `21.0` (lines 222-223); lighting scenes `"Welcome"` and `"Off"` (lines 225, 263); the VLAN naming scheme `Guest_VLAN_{room}` (lines 163, 267).
- Any new domain or event type requires editing these functions. There is no plug-in point (see `designing-plugin-contracts` for the pattern this would need).

**Events do not chain from one run to the next (Verified):**
- `src/ontology4tier/cli.py` lines 85, 88 default `--data` to `data/`, and `apply` writes its result to `output/state.ttl` (line 90 default, written at lines 72-74). Nothing reads that file back as input.
- Verified: applying a check-in for `res_8850` to `output/` succeeded; a check-out for the same reservation with the default `--data` was refused with "not checked in at this time". The check-out only succeeded when `--data` was pointed at the state file written by the check-in.
- Any multi-event workflow (a stay, a sequence of devices, a graph database feed) needs a real state store and an explicit "current state" input.

**No export or interchange format:**
- `output/README.md` describes generated files "such as the visualizer scene from `o4t export`", but `src/ontology4tier/cli.py` has only `check` and `apply`. There is no export command, no JSON-LD, RDF/XML or other serialisation, and no documented scene format for the visualizer. **Code reading.**
- `src/ontology4tier/events.py` `to_turtle` is the only serialiser.

**Packaging assumes a source checkout:**
- `src/ontology4tier/cli.py` line 15, `src/ontology4tier/access.py` line 9 and `src/ontology4tier/rules.py` line 13 locate `ontology/`, `data/`, `queries/` and `shapes/` as `Path(__file__).parents[2]`. That is correct only in an editable or source install; a wheel installed into site-packages would look for these directories under the Python lib directory.
- `pyproject.toml` has no `[tool.hatch.build]` include for those data directories.
- `CHANGELOG.md` line 40 records this as a known limitation ("Runs from a source checkout only").
- A graph-database or service deployment cannot start from an installed package until resource lookup goes through a package-data or configuration path.

**Companion visualizer is an external, unpinned contract:**
- `scripts/capture-visualizer.mjs` header comment pins screenshots to a specific visualizer commit, and the `inspect` capture clicks fixed pixel coordinates (`select: [684, 828]`) that the comment says must be moved "if the layout changes."
- `scripts/make_pages.py` line 36 hard-codes the visualizer repository URL. There is no shared schema between this repo and the visualizer, so integration will need one.

**Interoperability with W3C, SHACL and Protégé:**
- **Injected clock triple.** `src/ontology4tier/rules.py` lines 17-18 insert `<urn:o4t:check> <urn:o4t:at> ?at` into the data before validation, and several SPARQL constraints in `shapes/hotel.shacl.ttl` require that triple (lines 158, 171, 183, 284). A standard SHACL engine run on the data as published (without the injected triple) **silently passes** some rules. **Verified:** on the sample data with a check-out recorded and the clock not injected, a plain pyshacl run reported no R4 finding, while `o4t check` at a later time reported R4. The shapes header claims "a missing fact must be a finding, never a silent pass"; that holds for R2-active-period but not for R2-active-checkedout or R4-purge-kept.
- **Re-declared BFO.** `ontology/tier1-bfo.ttl` declares the BFO terms (with the real `obo:BFO_...` IRIs) inside a local ontology IRI, `https://example.org/o4t/tier1-bfo`. Importing the official BFO 2020 alongside it would produce duplicate class declarations.
- **Non-standard tier-2 and tier-3 modelling.** `ontology/tier2-middle.ttl` says it is "modelled on the Common Core Ontologies but not importing them". `ontology/tier3-vocabulary.ttl` gives the same resource both `skos:Concept` and `mid:CategoryTag`, which mixes SKOS and OWL typing. These are defensible, but they need to be documented as deliberate before anything is published for exchange.
- **Imports are ignored.** `src/ontology4tier/loader.py` loads every `ontology/*.ttl` and `data/*.ttl` file in a directory listing and does not resolve `owl:imports`. The `owl:imports` triples are only excluded from the unknown-term check (`loader.py` `p != OWL.imports`).
- **Only Turtle is written.** `to_turtle` is the sole output format. No OWL reasoning is performed (`inference="none"` in `rules.py`).

**Graph database and performance:**
- Every `apply` calls `rules.check` twice (`events.py` lines 151-154, `_accept`), and each `check` re-parses `shapes/hotel.shacl.ttl`, copies the whole graph in `identity.merge_guests`, and runs a full pyshacl validation. `cli.load_model` parses the ontology directory twice (once inside `load_model`, once for `schema`). Cost grows with the size of the whole dataset, not with the size of the change.
- `tests/perf/`, `tests/stress/` and `tests/system/` are present, but `tests/perf/.gitkeep` and `tests/stress/.gitkeep` are the only content of the first two (no benchmarks exist). There is no measured baseline to plan a graph-database move against.

**Course, book and articles:**
- The same articles exist twice: `articles/*.md` and `docs/articles/*.md`. `scripts/make_pages.py` `article_copies()` (lines 91-96) regenerates the second set with rewritten links. Two of the four pairs differ only by link rewriting today, but nothing checks that the generated copies are current. For a book or course this duplication multiplies.
- `spec/You-said-Help-me-draft-a-quick-article-on-4-tier-o.md` is an exported chat transcript (its header reads "Exported from Gemini") with a filename derived from the first line of the prompt. It is committed to a public repository and should be reviewed for content and provenance before anything else is published alongside it.

## Tech Debt

**Hard-coded domain logic in the event applier:**
- Issue: `_check_in` and `_check_out` in `src/ontology4tier/events.py` mix generic graph-update steps with hotel and IoT policy (see the blockers above).
- Files: `src/ontology4tier/events.py`
- Impact: adding a domain or event type means editing the core, and the policy values (21.0 °C, scene names) are not visible as data.
- Fix approach: move the device policy values into the ontology or a per-domain config file, and move the per-event rules into a registry keyed by event type.

**Redundant validation and parsing on every call:**
- Issue: `rules.check` re-parses the shapes file on each call (`src/ontology4tier/rules.py`, the `Graph().parse(SHAPES, ...)` line). `events.apply` validates before and after. `cli.load_model` parses the schema twice.
- Files: `src/ontology4tier/rules.py`, `src/ontology4tier/events.py`, `src/ontology4tier/cli.py`
- Impact: slow runs on larger data; wasted work that a graph database would make worse.
- Fix approach: cache the parsed shapes, parse the schema once, and check only the shapes whose focus nodes are touched by the event.

**Two identity mechanisms that disagree:**
- Issue: `identity.merge_guests` (used by `rules.check` and `events.apply`) merges records that share a loyalty number. `src/ontology4tier/access.py` (`who_can_open`) does not use `identity` at all; its SPARQL in `queries/who_can_open.rq` matches the exact same IRI in `hosp:forGuest` and `iot:issuedTo`.
- Files: `src/ontology4tier/access.py`, `src/ontology4tier/identity.py`, `queries/who_can_open.rq`
- Impact: see Known Bugs (a valid check-in can produce a key that `who_can_open` never grants).
- Fix approach: pass the canonical mapping into the query (for example as a `VALUES` table) or precompute merged facts in one place for both paths.

**Generated and vendored output committed alongside source:**
- Issue: `docs/assets/js/` (109 tracked files, built by `site-src/build.mjs`), `docs/index.html` (written by `scripts/make_pages.py`), and the two duplicated article sets are committed. Nothing in the repository regenerates or checks them; there is no CI workflow (no `.github/` directory).
- Files: `site-src/build.mjs`, `scripts/make_pages.py`, `docs/assets/js/`, `docs/index.html`, `docs/articles/`
- Impact: the published site can drift from `site-src/` and `articles/` without any signal.
- Fix approach: add a CI job that runs the build and fails on a diff, or stop committing built output.

**Stray file in the repository:**
- Issue: `spec/You-said-Help-me-draft-a-quick-article-on-4-tier-o.md` is an exported chat transcript with a prompt-derived filename.
- Files: `spec/You-said-Help-me-draft-a-quick-article-on-4-tier-o.md`
- Impact: clutter and an unclear provenance in a public repository.
- Fix approach: remove it, or move it out of the repository and keep the distilled decisions in `docs/plans/`.

**Fixed temporary filename in the writer:**
- Issue: `run_apply` writes `state.ttl.tmp` (`src/ontology4tier/cli.py` lines 72-74) before `os.replace`. Two concurrent runs with the same `--out` share the temporary name.
- Files: `src/ontology4tier/cli.py`
- Impact: low today (single-user CLI), a real risk once a service or batch loader runs concurrently.
- Fix approach: use `tempfile.NamedTemporaryFile` in the target directory, or a lock on `--out`.

## Known Bugs

**Access query disagrees with the rules about duplicate guest records (Code reading):**
- Symptoms: a guest whose check-in was recorded against a duplicate person record (sharing a loyalty number) passes `o4t apply` and `o4t check`, but `who_can_open` never returns a grant for that key, because its SPARQL requires `?reservation hosp:forGuest ?guest` and `iot:issuedTo ?guest` to be the same IRI.
- Files: `src/ontology4tier/access.py`, `queries/who_can_open.rq`, `src/ontology4tier/identity.py`
- Trigger: a check-in with a guest IRI that is not the reservation's own IRI but has the same loyalty number (the sample `data/hotel-ops.ttl` has three such records for LN-1001).
- Workaround: none in code. The access result is conservative (it denies), so this is a functional failure rather than an unsafe grant.

**Sample data leaves an active key after the stay (Verified):**
- Symptoms: `o4t check` exits with code 1 and reports `R2 data:MobileKey_441: active, but no reservation covers this time` at any time after the stay ends (2026-11-27T11:00:00Z in the data). The sample is therefore not "clean" at most times, although `tests/integration/test_rules.py` and `tests/torture/test_cli.py` test the clean case at a time within the stay.
- Files: `data/smart-building.ttl` (`data:MobileKey_441`, `iot:isActive true`), `data/hotel-ops.ttl`
- Trigger: `o4t check --at 2026-12-01T12:00:00Z`.
- Workaround: check at a time inside the stay. If this is the intended "stale key" demonstration (`docs/assets/examples/stale-key.svg` exists), it should be labelled as such in the data or the README, because a user running `o4t check` on the default data will otherwise see a failure.

**Tag query returns everything when the tag is unbound (Code reading):**
- Symptoms: `queries/tagged.rq` binds nothing itself; it relies on `initBindings={"tag": ...}` (as in `tests/unit/test_vocabulary.py`). Without the binding, `?narrower skos:broader* ?tag` matches zero-length, so every tagged resource is returned.
- Files: `queries/tagged.rq`
- Trigger: any caller that runs the file without the binding.
- Workaround: always pass `tag`. A `VALUES ?tag { ... }` guard or a Python wrapper that requires the argument would remove the trap.

**Silent pass for two rules outside the injected-clock path (Verified for R4, Code reading for R2-checkedout):**
- Symptoms: see "Interoperability" above. A standard SHACL validator run on the data without the injected `urn:o4t:check` triple does not report R4-purge-kept violations and does not report R2-active-checkedout violations.
- Files: `shapes/hotel.shacl.ttl` (R2-active-checkedout and R4-purge-kept SPARQL, which require `<urn:o4t:check> <urn:o4t:at> ?at`), `src/ontology4tier/rules.py` lines 17-18
- Trigger: validating the published data with a tool other than `o4t check`.
- Workaround: use `o4t check`. Fix: make the time an explicit input the shapes can read, or fail the validation when the clock triple is missing.

**Check-out removes every triple of a temporary record (Code reading):**
- Symptoms: `_check_out` deletes all triples where the payment token or ID scan is the subject (`events.py` line 274) and all triples where it is the object (line 275). Any future provenance or annotation on those records is removed with them.
- Files: `src/ontology4tier/events.py` lines 273-275
- Trigger: `o4t apply` with a check-out event.
- Workaround: none; this is the intended purge (R4) but it is broader than the rule needs. Restrict the deletion to the data properties the rule covers.

**Viewer crashes on a malformed `?doc=` value (Code reading):**
- Symptoms: `normalizeDocPath` calls `decodeURIComponent(input)` (`site-src/md-viewer.ts` line 56). A malformed percent-escape (for example `?doc=%E0%A4%A`) throws `URIError`. `openDoc` (line 252) and `fromUrl` (line 294) call it without a try, so the document stays "Loading" or blank and an unhandled rejection is logged.
- Files: `site-src/md-viewer.ts`
- Trigger: a hand-edited or crawled URL.
- Workaround: none. Wrap the decode in try/catch and return `null`.

## Security Considerations

**Event input hardening (positive, verified by tests):**
- `src/ontology4tier/events.py`: `NAME` restricts identifiers to `[A-Za-z0-9_]{1,64}`; values never become Turtle or SPARQL text; `MAX_BYTES` is 64 KiB; duplicate JSON keys are rejected; nesting-depth errors are caught. The comment at the top of the module states the design.
- Tests: `tests/unit/test_events.py` and `tests/system/test_events.py` (hostile names and values).

**Output path can overwrite a state file anywhere:**
- Risk: `run_apply` accepts any `--out` directory and writes `state.ttl` there. It refuses only when the directory already holds other `.ttl` files (`src/ontology4tier/cli.py` `run_apply`).
- Files: `src/ontology4tier/cli.py`
- Current mitigation: the "other data" check and an atomic `os.replace`.
- Recommendation: restrict `--out` to the repository's `output/` tree unless a flag confirms otherwise, once the CLI is used by anything other than a developer.

**Shell interpolation of `--match` in the verification runner:**
- Risk: `scripts/verify.sh` builds the test command as a string (`cmd_for`) and runs it with `bash -c "$c"`, with the `--match` value inserted unquoted (`-k $m`). A value with shell metacharacters would run them.
- Files: `scripts/verify.sh` (`cmd_for`, and the `bash -c` call)
- Current mitigation: the script is run by the developer on their own machine.
- Recommendation: pass arguments as an array, not a string.

**Viewer sanitisation is in place (positive):**
- `site-src/md-viewer.ts` line 137 runs `DOMPurify.sanitize` on rendered Markdown, forbids `style`, `form`, `iframe`, `object` and `embed`, escapes headings and links (`escapeHtml`, line 80), restricts documents to `.md`/`.markdown` with no `..` or absolute paths (`normalizeDocPath`), and configures Mermaid with `securityLevel: "strict"`.
- Residual: the `decodeURIComponent` crash above.

**Sample data is in a public repository:**
- Risk: `data/*.ttl` and `events/*.json` contain guest-like records (names, loyalty numbers, a check-in with an ID-scan record and a payment token). They are stated to be invented, and the R4 rule models removing such data, but git history keeps anything committed.
- Current mitigation: the files say "All people, rooms and numbers are invented" (`data/hotel-ops.ttl` header).
- Recommendation: keep the sample obviously synthetic, and state in `README.md` that real booking data must not be placed under `data/`.

**No dependency or security automation:**
- Risk: there is no CI, no Dependabot or equivalent, and no `pip-audit` or `npm audit` step.
- Files: no `.github/` directory; `uv.lock`, `site-src/package-lock.json`
- Current mitigation: lockfiles exist; `site-src/package.json` pins exact versions.
- Recommendation: add a scheduled audit for `uv.lock` and `site-src/package-lock.json`.

## Performance Bottlenecks

**Full-graph SHACL validation per event:**
- Problem: each `apply` validates the whole graph twice (before and after) with pyshacl.
- Files: `src/ontology4tier/events.py` (`_accept`, lines 151-154), `src/ontology4tier/rules.py` (`check`)
- Cause: the rules are checked over every focus node; `identity.merge_guests` copies the graph each time; `R3-guest-route` uses a transitive path (`iot:routesTo+`) over all VLANs.
- Improvement path: validate only the focus nodes touched by the event (the `touched` set in `_accept` already exists), and cache parsed shapes.

**Repeated parsing:**
- Problem: `cli.load_model` parses `ontology/` twice; `rules.check` parses `shapes/hotel.shacl.ttl` on every call; `events.to_turtle` re-parses its own output to verify it.
- Files: `src/ontology4tier/cli.py` (`load_model`), `src/ontology4tier/rules.py`, `src/ontology4tier/events.py` (`to_turtle`)
- Improvement path: parse once per process and pass graphs down.

**Viewer renders every document in full on open:**
- Problem: `site-src/md-viewer.ts` runs Markdown, KaTeX, highlight.js and Mermaid rendering over each document when it opens (`openDoc` calls `renderMarkdown` and `renderMermaid`).
- Files: `site-src/md-viewer.ts`, `site-src/build.mjs`
- Improvement path: load Mermaid only for documents that contain a Mermaid block (the bundle is already split with `splitting: true`, so a dynamic import is a small change).

## Fragile Areas

**Paths resolved from the source file location:**
- Files: `src/ontology4tier/cli.py` (`ROOT`), `src/ontology4tier/access.py` (`QUERY`), `src/ontology4tier/rules.py` (`SHAPES`), and every script under `scripts/` that uses `ROOT = Path(__file__).parents[1]`
- Why fragile: moving a module, or installing the package, silently changes what `parents[2]` points to.
- Safe modification: keep `src/ontology4tier/` at its current depth, and add a test that runs `o4t` from a directory outside the repository.
- Test coverage: `tests/torture/test_cli.py` `test_installed_command` requires `o4t` on `PATH` and fails with "o4t is not installed" otherwise, so it depends on the environment rather than on the code.

**Relative paths in the site build and smoke test:**
- Files: `site-src/build.mjs` (`../docs/assets`), `site-src/smoke.mjs` (`../docs`)
- Why fragile: both assume the working directory is `site-src/`.
- Safe modification: resolve from `import.meta.url`, as `scripts/capture-visualizer.mjs` already does for its output directory.

**Loading every file in a directory:**
- Files: `src/ontology4tier/cli.py` (`load_model`, `sorted(data.glob("*.ttl"))`, `sorted((ROOT / "ontology").glob("*.ttl"))`)
- Why fragile: any `.ttl` file dropped into `data/` or `ontology/` is loaded, including a stray copy of `output/state.ttl` or a draft. Duplicate IRIs across files merge silently.
- Safe modification: declare the file list in a manifest, and reject duplicate subjects across files.

**Sample data encodes the check results:**
- Files: `data/*.ttl`, `tests/unit/test_access.py` (`JANE`, `CHECK_IN`, `CHECK_OUT` constants), `tests/integration/test_rules.py`
- Why fragile: tests depend on exact sample values (times, room numbers, loyalty numbers). Changing a sample value breaks unrelated tests, and the "clean" state depends on the time chosen (see Known Bugs).
- Safe modification: build fixtures in the test, not from the shared sample files.

**Injected clock in the rules:**
- Files: `src/ontology4tier/rules.py` lines 17-18, `shapes/hotel.shacl.ttl`
- Why fragile: the shapes read a pseudo-resource (`urn:o4t:check`) that only `rules.check` creates.
- Safe modification: change the clock only together with every shape that reads it, and keep the `check(...)` tests in `tests/integration/test_rules.py` in the loop, since they exercise the rules at fixed times.

**Verification runner silently skips empty tiers:**
- Files: `scripts/verify.sh` (`TIERS=`, `all_stages`)
- Why fragile: the header says full mode runs "perf, stress, torture, security", but `scripts/verify.sh --list` shows no stages for perf, stress or security, because those directories contain only `.gitkeep` or do not exist. A full PASS therefore does not mean those tiers ran.
- Safe modification: make the runner print "no tests" for an empty tier, or fail when a documented tier has zero stages.

## Scaling Limits

**Single-process, single-file state:**
- Current capacity: one stay per run; the whole model is parsed into memory (rdflib, `loader.MAX_BYTES` 10 MiB per file).
- Limit: no concurrency control, no incremental update, and no persistence beyond one Turtle file.
- Scaling path: a triple store or graph database with transactional apply, and an event log as the source of truth.

**Loader size limit is per file, not per load:**
- Current capacity: `src/ontology4tier/loader.py` line 9, `MAX_BYTES = 10 * 1024 * 1024` per file; there is no limit on the number of files or total size.
- Limit: a directory of many domain files is loaded whole.
- Scaling path: lazy loading by domain, once domains are separate.

## Dependencies at Risk

**rdflib and pyshacl, with lower bounds only:**
- Risk: `pyproject.toml` pins `rdflib>=7` and `pyshacl>=0.40.2`. `uv.lock` pins the resolved versions, but the SHACL-SPARQL semantics that the shapes depend on (`sh:prefixes`, `sh:select` with pre-bound `$this`) are engine-specific; the clock-triple workaround is specific to how this code calls pyshacl.
- Impact: a different SHACL engine (Protégé plug-ins, TopBraid, or another pyshacl version) may give different findings.
- Migration plan: keep the shapes to SHACL-core plus documented SPARQL constraints, and add a cross-engine test that runs the same data through two validators.

**Front-end stack is large and pinned exactly:**
- Risk: `site-src/package.json` pins `mermaid` 11.17.2, `marked` 15.0.12, `dompurify` 3.5.1 and others exactly. Good for reproducibility, but there is no update process.
- Impact: security fixes in DOMPurify or marked will not reach the built site until someone updates them by hand.
- Migration plan: add a scheduled dependency update and rebuild `docs/assets/js/`.

## Missing Critical Features

**No export:** the visualizer integration and the ontology-exchange work need a serialisation step; `output/README.md` describes one that does not exist.

**No identity beyond loyalty number:** `src/ontology4tier/identity.py` merges records only on `hosp:loyaltyNumber`. Two different people with the same number are merged silently, and there is no review or alias table.

**No CI:** no workflow runs `scripts/verify.sh`, the site build, or the smoke test on push.

**No command for `who_can_open`:** stated in `README.md` (status paragraph). The query is reachable only from Python.

**No provenance or time model beyond `mid:occurredAt`:** events have one timestamp and no recorder, source or revision, which the audit requirement in the shapes implies.

## Test Coverage Gaps

**Event chaining across runs:**
- What's not tested: a sequence of events where each runs against the previous state (the failure described under Blockers).
- Files: `tests/system/test_events.py` (`test_a_whole_stay`, `test_check_out_revokes_and_purges`) run single-file scenarios.
- Risk: the "check-out after check-in" path works only when the caller supplies the state file manually.
- Priority: High.

**Access and identity consistency:**
- What's not tested: `who_can_open` for a key issued to a duplicate guest record.
- Files: `tests/unit/test_access.py`, `tests/unit/test_identity.py`
- Risk: the Known Bug above goes unnoticed.
- Priority: High.

**Plain-SHACL behaviour:**
- What's not tested: the published shapes run with a standard validator and without the injected clock.
- Files: `tests/integration/test_rules.py`
- Risk: interoperability claims are untested; silent passes stay hidden.
- Priority: High before any exchange or Protégé work.

**Tag query without a binding:**
- What's not tested: `queries/tagged.rq` run without `tag` bound.
- Files: `tests/unit/test_vocabulary.py`
- Risk: a caller gets every tagged item.
- Priority: Medium.

**Viewer:**
- What's not tested: malformed `?doc=` values, and the built output matching `site-src/`.
- Files: `site-src/smoke.mjs` (headless Chrome run, not in `scripts/verify.sh`)
- Risk: regressions in the public site go unnoticed unless someone runs the smoke test by hand.
- Priority: Medium.

**Empty verification tiers:**
- What's not tested: performance, stress and security tiers have no tests (`tests/perf/`, `tests/stress/` hold only `.gitkeep`; there is no `tests/security/`).
- Files: `tests/perf/.gitkeep`, `tests/stress/.gitkeep`, `scripts/verify.sh`
- Risk: a graph-database move would have no baseline and no regression gate.
- Priority: Medium.

---

*Concerns audit: 2026-12-13*

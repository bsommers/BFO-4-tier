---
phase: 01-finish-the-class-demo
verified: 2026-12-16T04:56:46Z
status: human_needed
score: 21/21 must-haves verified
covered_files: [".gitignore", ".planning/phases/01-finish-the-class-demo/01-01-PLAN.md", ".planning/phases/01-finish-the-class-demo/01-01-SUMMARY.md", ".planning/phases/01-finish-the-class-demo/01-02-PLAN.md", ".planning/phases/01-finish-the-class-demo/01-02-SUMMARY.md", ".planning/phases/01-finish-the-class-demo/01-03-PLAN.md", ".planning/phases/01-finish-the-class-demo/01-03-SUMMARY.md", ".planning/phases/01-finish-the-class-demo/01-04-PLAN.md", ".planning/phases/01-finish-the-class-demo/01-04-SUMMARY.md", ".planning/phases/01-finish-the-class-demo/01-05-PLAN.md", ".planning/phases/01-finish-the-class-demo/01-05-SUMMARY.md", ".planning/phases/01-finish-the-class-demo/01-06-PLAN.md", ".planning/phases/01-finish-the-class-demo/01-06-SUMMARY.md", ".planning/phases/01-finish-the-class-demo/01-07-PLAN.md", ".planning/phases/01-finish-the-class-demo/01-07-SUMMARY.md", ".planning/phases/01-finish-the-class-demo/01-08-PLAN.md", ".planning/phases/01-finish-the-class-demo/01-08-SUMMARY.md", ".planning/phases/01-finish-the-class-demo/01-09-PLAN.md", ".planning/phases/01-finish-the-class-demo/01-09-SUMMARY.md", ".planning/phases/01-finish-the-class-demo/01-10-PLAN.md", ".planning/phases/01-finish-the-class-demo/01-10-SUMMARY.md", "CHANGELOG.md", "README.md", "articles/why-four-tiers-in-a-hotel.md", "data/hotel-ops.ttl", "docs/README.md", "docs/architecture.md", "docs/articles/why-four-tiers-in-a-hotel.md", "docs/assets/article/hotel-tiers.webp", "docs/assets/article/mobile-key.webp", "docs/assets/article/spa-domain.webp", "docs/class/01-why-four-tiers.md", "docs/class/02-bfo-kinds-and-roles.md", "docs/class/03-middle-and-domain-tiers.md", "docs/class/04-identity-and-sparql.md", "docs/class/05-open-world-and-shacl.md", "docs/class/06-events-and-time.md", "docs/class/07-add-a-domain.md", "docs/class/README.md", "docs/class/conftest.py", "docs/class/exercises/01/solution/answers.json", "docs/class/exercises/01/start/answers.json", "docs/class/exercises/02/solution/data/hotel-ops.ttl", "docs/class/exercises/02/solution/ontology/tier3-hospitality.ttl", "docs/class/exercises/02/start/data/hotel-ops.ttl", "docs/class/exercises/02/start/ontology/tier3-hospitality.ttl", "docs/class/exercises/03/solution/ontology/tier3-iot-security.ttl", "docs/class/exercises/03/start/ontology/tier3-iot-security.ttl", "docs/class/exercises/04/solution/data/hotel-ops.ttl", "docs/class/exercises/04/solution/data/smart-building.ttl", "docs/class/exercises/04/start/data/hotel-ops.ttl", "docs/class/exercises/04/start/data/smart-building.ttl", "docs/class/exercises/05/solution/data/security-network.ttl", "docs/class/exercises/05/start/data/security-network.ttl", "docs/class/exercises/06/solution/data/hotel-ops.ttl", "docs/class/exercises/06/solution/data/smart-building.ttl", "docs/class/exercises/06/start/data/hotel-ops.ttl", "docs/class/exercises/06/start/data/smart-building.ttl", "docs/class/exercises/07/solution/data/spa-ops.ttl", "docs/class/exercises/07/solution/ontology/tier3-spa.ttl", "docs/class/exercises/07/start/data/spa-ops.ttl", "docs/class/exercises/07/start/ontology/tier3-spa.ttl", "docs/class/test_lesson_01.py", "docs/class/test_lesson_02.py", "docs/class/test_lesson_03.py", "docs/class/test_lesson_04.py", "docs/class/test_lesson_05.py", "docs/class/test_lesson_06.py", "docs/class/test_lesson_07.py", "docs/how-to.md", "docs/identity-and-access.md", "docs/index.html", "docs/plans/001-four-tier-demo.md", "docs/running.md", "docs/usermanual/03-the-sample-stay.md", "docs/usermanual/07-troubleshooting-and-faq.md", "docs/usermanual/README.md", "output/README.md", "pyproject.toml", "schemas/scene-1.0.0.schema.json", "scripts/capture-article.mjs", "scripts/make_pages.py", "src/ontology4tier/access.py", "src/ontology4tier/cli.py", "src/ontology4tier/export.py", "src/ontology4tier/loader.py", "src/ontology4tier/model.py", "src/ontology4tier/rules.py", "tests/conftest.py", "tests/integration/test_export_scene.py", "tests/integration/test_rules.py", "tests/stress/test_scale.py", "tests/system/load_scene.mjs", "tests/system/test_events.py", "tests/system/test_export_loader.py", "tests/system/test_lessons.py", "tests/torture/test_cli.py", "tests/unit/test_access.py", "tests/unit/test_export.py", "uv.lock"]
covered_digest: "v3:sha256:24528dc810ef9408149e30e440a9ce7263f81aca98e197e4728bdec407060570"
behavior_unverified: 0
overrides_applied: 0
re_verification:
  previous_status: gaps_found
  previous_score: 16/17
  gaps_closed:
    - "Checking and exporting at least 5,000 Tier 4 instances through the command line takes under 30 s (EXP-03)"
  gaps_remaining: []
  regressions: []
human_verification:
  - test: "Run `uv run o4t export`, start the visualizer and load output/hotel-4tier.json with the file button (pending from 01-01)."
    expected: "No error banner; four tiers with nine graphs; MobileKey_441 can be selected and its chain can be followed to BFO."
    why_human: "Layout and interaction need a person. Note: the Cross-Tier Lineage panel lists only 'mobile key' and 'authentication token', so the climb to BFO has to be followed edge by edge."
  - test: "In a new directory, follow 'Before you start' in docs/class/README.md word for word and open the address (pending from 01-04)."
    expected: "Clone, checkout of 76f39d7, install and start succeed; the header has the file button."
    why_human: "Needs a browser and a clone from GitHub as a learner would make it."
  - test: "Read lessons 1 and 2 as someone who knows Python and git but no RDF, and do the lesson 1 exercise with the visualizer (pending from 01-04)."
    expected: "Every term is explained before use; the exercise can be done from the page and the visualizer alone."
    why_human: "Readability for a newcomer is a judgement (D-08)."
  - test: "Read lessons 3 to 5 as a newcomer and do each exercise by hand (pending from 01-06)."
    expected: "Lesson 4 teaches SPARQL and lesson 5 teaches SHACL well enough from zero."
    why_human: "Judgement (D-08)."
  - test: "Read lessons 6 and 7 as a newcomer and do each exercise by hand (pending from 01-07)."
    expected: "Both can be completed from the page alone."
    why_human: "Judgement (D-08)."
  - test: "Load output/hotel-spa.json, made from your own lesson 7 spa or the solution, with the file button (pending from 01-07, roadmap criterion 4)."
    expected: "The spa graphs show in Tier 3 and Tier 4, linked to hotel nodes, with no error banner."
    why_human: "The loader accepts the file, but only a person can confirm what is drawn."
  - test: "Open the three images under docs/assets/article/ (pending from 01-08)."
    expected: "Readable labels; four tiers, MobileKey_441 with its lineage, the spa graphs; no local paths or personal information."
    why_human: "Visual quality. Node labels in hotel-tiers.webp and spa-domain.webp are too small to read at article width; the owner decides whether that is acceptable."
  - test: "Read articles/why-four-tiers-in-a-hotel.md and check each claim against the command shown for it (pending from 01-09, roadmap criterion 5)."
    expected: "No claim goes beyond what a command or file in the repository does."
    why_human: "Truthfulness of prose is a judgement."
  - test: "Sign off the judgment-tier prohibitions of plans 01-01 to 01-10 (table 'Prohibitions' below)."
    expected: "Each is confirmed or rejected; decide on the state-folder caveat (review WR-01)."
    why_human: "unverified-prohibition: the verdicts in this report are non-authoritative."
---

# Phase 1: Finish the Class Demo Verification Report

**Phase Goal:** A student can take all seven lessons on the hotel model, from reading the tiers to viewing their own spa domain in the visualizer
**Verified:** 2026-12-16T04:56:46Z
**Status:** human_needed
**Re-verification:** Yes, after gap closure plan 01-10

The one earlier gap (EXP-03, the 30 s budget) is closed: the installed commands now take 7.3 to 7.4 s for 5,004 instances, with the same rule findings as before. All automated checks pass. What is left needs a person: the browser, readability and prose checks, and the prohibition sign-off.

## Goal Achievement

### Observable Truths

Truths 2 and 18 to 21 were checked in full. The others were regression-checked.

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | SC1a / EXP-01: two exports are byte-identical and match the schema | VERIFIED | Two exports with different hash seeds compared equal (81 nodes, 117 edges, 9 graphs, schemaVersion 1.0.0) and validated with jsonschema |
| 2 | SC1b / EXP-03: check and export of 5,000 instances under 30 s; at most 15.0 s on the development host | VERIFIED | Installed commands, 5 runs: 7.3 to 7.4 s (check 6.5 to 6.6 s, export 0.8 to 0.9 s) at 1-minute load 3.3 to 5.0; 5,004 instances, 5,059 nodes, `no findings` |
| 3 | SC2 / EXP-02: the visualizer accepts the file; without OGV_DIR the test is skipped | VERIFIED | Loader test passed against a copy of commit 76f39d7; without OGV_DIR: `SKIPPED ... OGV_DIR not set`; a schemaVersion 2.0.0 file was refused |
| 4 | SC3 / CRS-01, CLI-01: each lesson fails on start and passes on solution; who-can-open answers lesson 4 | VERIFIED | In a scratch clone, all 7: no work folder rc=1, start copy rc=1, solution copy rc=0; every shown output on the lesson pages reproduced |
| 5 | SC4: the learner adds a spa domain without editing Tiers 1-2, exports and sees it | VERIFIED | A spa with changed term names passed the lesson 7 check, exported 88 nodes and 128 edges and was accepted by the pinned loader; ontology/ and data/ unchanged. Own-screen viewing is a human item |
| 6 | SC5 / PUB-01: the article, with screenshots from the export, claims only what the demo does | VERIFIED | 9 of 9 bash blocks printed exactly the shown output; article and images unchanged since the previous report. Judgement on prose is a human item |
| 7 | Export limits, numeric and time precision, deduplication, empty input, ordering (01-02) | VERIFIED | `unit:test_export` passed |
| 8 | who-can-open prints a grant or `no one`; bad room, name or time exits 2 (01-03) | VERIFIED | Run here: rc 0, 0, 2, 2, 2 as specified |
| 9 | Guests merge only by shared non-blank loyalty number (01-03) | VERIFIED | `unit:test_access` and `unit:test_identity` passed |
| 10 | State chaining, `--fresh`, corrupt state never replaced by seed data (01-03) | VERIFIED | `torture:test_cli` passed; code unchanged |
| 11 | `--overlay` replaces and adds files, ignores state, rejects an empty folder (01-03) | VERIFIED | `torture:test_cli` passed; used by lessons 2-7 |
| 12 | data/ stays a stay in progress and says so (01-03) | VERIFIED | data/ unchanged |
| 13 | Lesson form, separate folders, guard, order, newcomer setup text (01-04) | VERIFIED | `system:test_lessons` passed; missing-folder runs failed |
| 14 | Lessons 3-5 pass only on the intended fix (01-06) | VERIFIED | Start copies fail by assertion, solutions pass; lesson files unchanged since the deletion trials of the first pass |
| 15 | Lessons 6-7 pass conditions (01-07) | VERIFIED | As truth 14; truth 5 for lesson 7 |
| 16 | Docs, catalog and Plan 001 describe the new commands (01-05) | VERIFIED | `unit:test_pages` passed; docs/ unchanged |
| 17 | Seven lessons linked in order; class and article linked and on the site (01-09) | VERIFIED | Completeness test in `system:test_lessons` passed |
| 18 | T14 times the installed command in subprocesses (01-10) | VERIFIED | Two `subprocess.run` calls of `o4t`; with the pre-change `rules.py` it failed at 35.9 s, with the current one it passes. See review note on `PATH` below |
| 19 | Each of the nine SPARQL constraints reports the same rule, focus and message, with two stays, either one broken (01-10) | VERIFIED | `tests/integration/test_rules.py` 61 passed; 60 of them also pass on the pre-change `rules.py`; a planted stale-bindings fault made 9 fail; old-against-new comparison identical (below) |
| 20 | One check parses each rule query once (01-10) | VERIFIED | `test_each_rule_query_is_parsed_once` passes, and is the one test that fails on the pre-change `rules.py` |
| 21 | REQUIREMENTS.md marks EXP-03 Complete only after the measured times meet the target (01-10) | VERIFIED | Marked Complete; the times measured here meet the target |

**Score:** 21/21 truths verified (0 present, behavior-unverified)

### Rule Findings Against the Pre-Change Code

`check` from commit fa70029 and the current `check` were run on the same graphs.

| Input | Comparisons | With findings | Differences |
|-------|-------------|---------------|-------------|
| Seed data and the 14 exercise start and solution sets, at 4 times | 60 | 20 | 0 |
| Randomly broken copies of the seed data (R1-R4, 32 distinct messages) | 300 | 240 | 0 |

`shapes/`, `data/` and `ontology/` are unchanged since the previous report.

### Required Artifacts and Key Links

`gsd-tools query verify.artifacts` and `verify.key-links` returned all passed and all verified for plans 01-01 to 01-10. The new wiring (the prepared-query graph handed to pyshacl) is exercised by the parse-once test and by the measured speed.

### Data-Flow Trace (Level 4)

| Artifact | Source | Produces Real Data | Status |
|----------|--------|--------------------|--------|
| Exported scene | model Turtle files and `shapes/hotel.shacl.ttl` through `to_scene` | Yes (81 nodes; 88 with the changed spa) | FLOWING |
| Article screenshots | the export loaded into the visualizer (first pass; images unchanged) | Yes | FLOWING |

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
|----------|---------|--------|--------|
| Full suite | `scripts/verify.sh` with OGV_DIR set, load about 4 | PASS 21/21 | PASS |
| Installed commands | `o4t check` then `o4t export`, 5,004 instances, 5 runs, load 3.3 to 5.0 | 7.3 to 7.4 s | PASS |
| Same through `uv run` | one run | 7.3 s, export identical | PASS |
| T14 on the pre-change `rules.py` | scratch clone, load 4.6 | failed, 35.9 s | as expected |
| Lesson pages and article | bash blocks in a scratch clone | shown outputs reproduced | PASS |

The verification host has 16 cores and 32 threads. Load figures are 1-minute averages.

### Probe Execution

No probes are declared or present.

### Requirements Coverage

All six phase IDs appear in plan frontmatter, and REQUIREMENTS.md maps no other ID to Phase 1, so none is orphaned.

| Requirement | Source Plans | Status | Evidence |
|-------------|--------------|--------|----------|
| EXP-01 | 01-01, 01-02, 01-05 | SATISFIED | Truths 1, 7 |
| EXP-02 | 01-01, 01-02 | SATISFIED | Truth 3 |
| EXP-03 | 01-02, 01-10 | SATISFIED | Truths 2, 18-21 |
| CLI-01 | 01-03, 01-05 | SATISFIED | Truths 8-11 |
| CRS-01 | 01-04, 01-06, 01-07, 01-09 | SATISFIED (human judgement pending) | Truths 4, 13-15, 17 |
| PUB-01 | 01-08, 01-09 | SATISFIED (human judgement pending) | Truth 6 |

### Prohibitions

All are judgment-tier. These verdicts are non-authoritative and need the sign-off listed above (unverified-prohibition, human review recommended).

| Prohibition | Verdict |
|-------------|---------|
| No write into the visualizer checkout | Held: its status was unchanged by the suite run |
| 30 s budget not met by simpler data, a raised budget, a skipped or weakened rule, or changed findings output (01-02, 01-10) | Held: T14 data, `STAYS`, budget, shapes and model unchanged; findings identical |
| EXP-03 not marked Complete on an in-process timing or a missed target (01-10) | Held: T14 times the installed command and the times meet the target |
| No guest join except by loyalty number | Held |
| No answer from a leftover state file without naming it, no fallback when unreadable | Held for `state.ttl`. Caveat: review WR-01 says other .ttl files in the state folder are merged without being named |
| No "solved" after deleting the tested facts | Held on the deletions tried in the first pass; lesson files unchanged |
| No real person, booking or business | Held |
| No claim of behaviour the demo lacks (lessons and article) | Held on reading |
| No picture of the built-in sample presented as the export | Held |

### Anti-Patterns and Open Review Findings

No TBD, FIXME, XXX, TODO or HACK marker and no local absolute path was found in the files changed by plan 01-10.

01-REVIEW.md has 7 warnings and 7 info findings, all dispositioned `open`. 01-REVIEW-GAPS.md adds 2 warnings and 3 info findings on plan 01-10, which 01-REVIEW-DISPOSITION.md does not list yet. None was reproduced here; none breaks a roadmap criterion on the shipped data.

| Finding | Severity | Why it matters for this phase |
|---------|----------|-------------------------------|
| WR-01 extra files in the state folder are loaded | Warning | Wrong answers; touches the state-file prohibition |
| WR-02 relative IRI puts the working directory into the export | Warning | A learner's lesson 7 file could disclose folder names |
| WR-04 a file named `shapes.ttl` is absorbed into the rules graph | Warning | Affects learner file naming |
| WR-06 rule text shows `{?other}` placeholders in the visualizer | Warning | A learner sees it on rule nodes |
| WR-03, WR-05, WR-07 | Warning | Mistyped `--data` with overlay; dropped labels; start-state test accepts any assertion |
| Gap review WR-01: T14 takes `o4t` from `PATH` | Warning | Run outside `uv run` or an activated environment, T14 could fail or time another install. `scripts/verify.sh` uses `uv run` |
| Gap review WR-02: prepared-query cache keyed by query text only | Warning | No current caller passes its own namespaces; findings are unaffected |

Info: the visualizer checkout in use is at a later commit than the pinned 76f39d7 (the loader checks were run against a copy of the pin). 01-VALIDATION.md is still `draft`.

### Advisory (New Scope, Unevidenced)

None.

### Human Verification Required

The nine items in the frontmatter `human_verification` list: the two visualizer loads (hotel and spa), the class setup from a fresh directory, newcomer read-throughs of lessons 1-2, 3-5 and 6-7, the article images, the article's claims, and the prohibition sign-off.

### Gaps Summary

No gaps. EXP-03 is met with about four times the margin, and the rule findings are unchanged.

---

_Verified: 2026-12-16T04:56:46Z_
_Verifier: Claude (gsd-verifier)_

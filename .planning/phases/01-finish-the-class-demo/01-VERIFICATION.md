---
phase: 01-finish-the-class-demo
verified: 2026-12-16T01:09:24Z
status: gaps_found
score: 16/17 must-haves verified
covered_files: [".gitignore", ".planning/phases/01-finish-the-class-demo/01-01-PLAN.md", ".planning/phases/01-finish-the-class-demo/01-01-SUMMARY.md", ".planning/phases/01-finish-the-class-demo/01-02-PLAN.md", ".planning/phases/01-finish-the-class-demo/01-02-SUMMARY.md", ".planning/phases/01-finish-the-class-demo/01-03-PLAN.md", ".planning/phases/01-finish-the-class-demo/01-03-SUMMARY.md", ".planning/phases/01-finish-the-class-demo/01-04-PLAN.md", ".planning/phases/01-finish-the-class-demo/01-04-SUMMARY.md", ".planning/phases/01-finish-the-class-demo/01-05-PLAN.md", ".planning/phases/01-finish-the-class-demo/01-05-SUMMARY.md", ".planning/phases/01-finish-the-class-demo/01-06-PLAN.md", ".planning/phases/01-finish-the-class-demo/01-06-SUMMARY.md", ".planning/phases/01-finish-the-class-demo/01-07-PLAN.md", ".planning/phases/01-finish-the-class-demo/01-07-SUMMARY.md", ".planning/phases/01-finish-the-class-demo/01-08-PLAN.md", ".planning/phases/01-finish-the-class-demo/01-08-SUMMARY.md", ".planning/phases/01-finish-the-class-demo/01-09-PLAN.md", ".planning/phases/01-finish-the-class-demo/01-09-SUMMARY.md", "CHANGELOG.md", "README.md", "articles/why-four-tiers-in-a-hotel.md", "data/hotel-ops.ttl", "docs/README.md", "docs/architecture.md", "docs/articles/why-four-tiers-in-a-hotel.md", "docs/assets/article/hotel-tiers.webp", "docs/assets/article/mobile-key.webp", "docs/assets/article/spa-domain.webp", "docs/class/01-why-four-tiers.md", "docs/class/02-bfo-kinds-and-roles.md", "docs/class/03-middle-and-domain-tiers.md", "docs/class/04-identity-and-sparql.md", "docs/class/05-open-world-and-shacl.md", "docs/class/06-events-and-time.md", "docs/class/07-add-a-domain.md", "docs/class/README.md", "docs/class/conftest.py", "docs/class/exercises/01/solution/answers.json", "docs/class/exercises/01/start/answers.json", "docs/class/exercises/02/solution/data/hotel-ops.ttl", "docs/class/exercises/02/solution/ontology/tier3-hospitality.ttl", "docs/class/exercises/02/start/data/hotel-ops.ttl", "docs/class/exercises/02/start/ontology/tier3-hospitality.ttl", "docs/class/exercises/03/solution/ontology/tier3-iot-security.ttl", "docs/class/exercises/03/start/ontology/tier3-iot-security.ttl", "docs/class/exercises/04/solution/data/hotel-ops.ttl", "docs/class/exercises/04/solution/data/smart-building.ttl", "docs/class/exercises/04/start/data/hotel-ops.ttl", "docs/class/exercises/04/start/data/smart-building.ttl", "docs/class/exercises/05/solution/data/security-network.ttl", "docs/class/exercises/05/start/data/security-network.ttl", "docs/class/exercises/06/solution/data/hotel-ops.ttl", "docs/class/exercises/06/solution/data/smart-building.ttl", "docs/class/exercises/06/start/data/hotel-ops.ttl", "docs/class/exercises/06/start/data/smart-building.ttl", "docs/class/exercises/07/solution/data/spa-ops.ttl", "docs/class/exercises/07/solution/ontology/tier3-spa.ttl", "docs/class/exercises/07/start/data/spa-ops.ttl", "docs/class/exercises/07/start/ontology/tier3-spa.ttl", "docs/class/test_lesson_01.py", "docs/class/test_lesson_02.py", "docs/class/test_lesson_03.py", "docs/class/test_lesson_04.py", "docs/class/test_lesson_05.py", "docs/class/test_lesson_06.py", "docs/class/test_lesson_07.py", "docs/how-to.md", "docs/identity-and-access.md", "docs/index.html", "docs/plans/001-four-tier-demo.md", "docs/running.md", "docs/usermanual/03-the-sample-stay.md", "docs/usermanual/07-troubleshooting-and-faq.md", "docs/usermanual/README.md", "output/README.md", "pyproject.toml", "schemas/scene-1.0.0.schema.json", "scripts/capture-article.mjs", "scripts/make_pages.py", "src/ontology4tier/access.py", "src/ontology4tier/cli.py", "src/ontology4tier/export.py", "src/ontology4tier/loader.py", "src/ontology4tier/model.py", "tests/conftest.py", "tests/integration/test_export_scene.py", "tests/stress/test_scale.py", "tests/system/load_scene.mjs", "tests/system/test_events.py", "tests/system/test_export_loader.py", "tests/system/test_lessons.py", "tests/torture/test_cli.py", "tests/unit/test_access.py", "tests/unit/test_export.py", "uv.lock"]
covered_digest: "v3:sha256:23ffd4e593c573c0c0a6916b817f7e53713bb9bccb85f2f60beddb9afd03a2fa"
behavior_unverified: 0
overrides_applied: 0
gaps:
  - truth: "Checking and exporting at least 5,000 Tier 4 instances through the command line takes under 30 s (EXP-03, roadmap criterion 1)"
    status: failed
    reason: "On the verification workstation the installed commands took 33.0 to 34.2 s for 5,004 instances at 1-minute load 1.1 to 2.5. T14 times main() inside the pytest process and reads 28.8 to 29.6 s when the machine is fairly quiet, and failed at 30.2 to 32.0 s at load 5 to 10. scripts/verify.sh ended FAIL 1/21 (stress:test_scale)."
    artifacts:
      - path: "src/ontology4tier/rules.py"
        issue: "The check dominates the time (export alone is under 1 s). The 01-02 summary reports that pyshacl re-parses each SPARQL constraint for every focus node; not re-profiled here."
      - path: "tests/stress/test_scale.py"
        issue: "In-process timing reads about 4 s lower than the commands a user runs, and the margin under 30 s is about 1 s on this host."
    missing:
      - "Bring check plus export of 5,004 instances clearly under 30 s through the installed o4t command (for example by caching the parsed constraint queries)"
      - "Make T14 time the installed command in a subprocess, so it measures what EXP-03 states"
      - "Or: the owner names the reference machine for the budget and records an override"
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
  - test: "Sign off the judgment-tier prohibitions of plans 01-01 to 01-09 (table 'Prohibitions' below)."
    expected: "Each is confirmed or rejected; decide on the state-folder caveat (review WR-01)."
    why_human: "unverified-prohibition: the verdicts in this report are non-authoritative."
---

# Phase 1: Finish the Class Demo Verification Report

**Phase Goal:** A student can take all seven lessons on the hotel model, from reading the tiers to viewing their own spa domain in the visualizer
**Verified:** 2026-12-16T01:09:24Z
**Status:** gaps_found
**Re-verification:** No, initial verification

The student path in the goal works in everything that could be run here: all seven lesson checks, every lesson-page command with a shown output, and a spa domain with new names that exports and is accepted by the pinned visualizer's loader. The one failed must-have is the 30 s budget (EXP-03).

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | SC1a / EXP-01: two exports are byte-identical and match the schema | VERIFIED | Two CLI exports with different hash seeds compared equal (81 nodes, 117 edges, 9 graphs, schemaVersion 1.0.0) and validated with jsonschema; T12 passed |
| 2 | SC1b / EXP-03: check and export of 5,000 instances under 30 s | FAILED | Installed commands: 33.0 to 34.2 s. See Behavioral Spot-Checks |
| 3 | SC2 / EXP-02: the visualizer accepts the file; without OGV_DIR the test is skipped | VERIFIED | T13 passed with OGV_DIR set; `load_scene.mjs` printed `ok` against a copy of commit 76f39d7 and rejected schemaVersion 2.0.0; without OGV_DIR: `SKIPPED ... OGV_DIR not set`; hotel-tiers.webp shows the export drawn |
| 4 | SC3 / CRS-01, CLI-01: each lesson fails on start and passes on solution; who-can-open answers lesson 4 | VERIFIED | In a scratch clone, all 7: no work folder rc=1, start copy rc=1 by assertion, solved copy rc=0; lesson 4 command answers as the page shows |
| 5 | SC4: the learner adds a spa domain without editing Tiers 1-2, exports and sees it | VERIFIED | A spa written with names other than the solution's passed the lesson 7 check, exported 83 nodes and 120 edges and was accepted by the pinned loader; spa-domain.webp shows the solution spa. Own-screen viewing is a human item |
| 6 | SC5 / PUB-01: the article, with screenshots from the export, claims only what the demo does | VERIFIED | 9 of 9 bash blocks printed exactly the shown output; the before/after table matches a triple diff; the three images show this export. Judgement on prose is a human item |
| 7 | Export limits, numeric and time precision, deduplication, empty input, ordering (01-02) | VERIFIED | `unit:test_export` passed |
| 8 | who-can-open prints a grant or `no one`; bad room, name or time exits 2 (01-03) | VERIFIED | Run here: rc 0, 0, 2, 2, 2 as specified |
| 9 | Guests merge only by shared non-blank loyalty number (01-03) | VERIFIED | `access.py` uses `merge_guests`; `unit:test_access` passed |
| 10 | State chaining, `--fresh`, corrupt state never replaced by seed data (01-03) | VERIFIED | `model.resolve_data` and `cli.choose_data` read; `torture:test_cli` passed |
| 11 | `--overlay` replaces and adds files, ignores state, rejects an empty folder (01-03) | VERIFIED | Overlay tests in `torture:test_cli` passed; used by lessons 2-7 |
| 12 | data/ stays a stay in progress and says so (01-03) | VERIFIED | Comment in data/hotel-ops.ttl |
| 13 | Lesson form, separate folders, guard, order, newcomer setup text (01-04) | VERIFIED | All 7 pages and index present; missing-folder runs failed; `system:test_lessons` passed |
| 14 | Lessons 3-5 pass only on the intended fix (01-06) | VERIFIED | Start copies fail for the intended reason; deleting device classes, the key or the isolation claims does not pass |
| 15 | Lessons 6-7 pass conditions (01-07) | VERIFIED | Deleting the check-out record or the key does not pass lesson 6; truth 5 for lesson 7 |
| 16 | Docs, catalog and Plan 001 describe the new commands (01-05) | VERIFIED | Catalog entries present; `unit:test_pages` passed; the only "no export / no merge" lines left are in the 0.1.0 changelog entry and a dated checkpoint note |
| 17 | Seven lessons linked in order; class and article linked and on the site (01-09) | VERIFIED | Completeness test in `system:test_lessons` passed; site copy differs from the source only in relative links |

**Score:** 16/17 truths verified (0 present, behavior-unverified)

### Required Artifacts and Key Links

`gsd-tools query verify.artifacts` and `verify.key-links` returned all passed and all verified for plans 01-01 to 01-09. Wiring was also exercised by running the commands: export, who-can-open, the seven checkers and the loader script.

### Data-Flow Trace (Level 4)

| Artifact | Source | Produces Real Data | Status |
|----------|--------|--------------------|--------|
| Exported scene | model Turtle files and `shapes/hotel.shacl.ttl` through `to_scene` | Yes (81 nodes; 87 with the spa) | FLOWING |
| Article screenshots | the export loaded into the visualizer | Yes (graph names that only the export has) | FLOWING |

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
|----------|---------|--------|--------|
| Full suite | `scripts/verify.sh` with OGV_DIR set | 20 stages pass, `stress:test_scale` fails | FAIL |
| T14 alone, load 8 to 10 | `pytest tests/stress/test_scale.py`, 3 runs | 32.0, 31.4, 31.1 s | FAIL |
| T14 alone, load 2 to 4 | same, 6 runs | 28.8 to 29.6 s | PASS |
| Installed commands, load 1.1 to 2.5 | `o4t check` then `o4t export`, 5,004 instances | 33.0 to 34.2 s | FAIL |
| Lesson pages | every bash block, in a scratch clone | shown outputs reproduced | PASS |
| Article | every bash block | 9 of 9 match | PASS |

The verification host has 16 cores and 32 threads. Load figures are 1-minute averages. The 01-02 summary reports 21.3 s on another Linux host, timed in-process; that was not re-measured. Why the in-process timing is lower than the commands was not determined.

### Probe Execution

No probes are declared or present.

### Requirements Coverage

All six phase IDs appear in plan frontmatter, and REQUIREMENTS.md maps no other ID to Phase 1, so none is orphaned.

| Requirement | Source Plans | Status | Evidence |
|-------------|--------------|--------|----------|
| EXP-01 | 01-01, 01-02, 01-05 | SATISFIED | Truths 1, 7 |
| EXP-02 | 01-01, 01-02 | SATISFIED | Truth 3 |
| EXP-03 | 01-02 | BLOCKED | Truth 2. REQUIREMENTS.md marks it Complete |
| CLI-01 | 01-03, 01-05 | SATISFIED | Truths 8-11 |
| CRS-01 | 01-04, 01-06, 01-07, 01-09 | SATISFIED | Truths 4, 13-15, 17 |
| PUB-01 | 01-08, 01-09 | SATISFIED (human judgement pending) | Truth 6 |

### Prohibitions

All are judgment-tier. These verdicts are non-authoritative and need the sign-off listed above (unverified-prohibition, human review recommended).

| Prohibition | Verdict |
|-------------|---------|
| No write into the visualizer checkout | Held: its status was unchanged by these runs |
| 30 s budget not met by simpler data, a raised budget or a skipped rule | Held |
| No guest join except by loyalty number | Held |
| No answer from a leftover state file without naming it, no fallback when unreadable | Held for `state.ttl`. Caveat: review WR-01 says other .ttl files in the state folder are merged without being named |
| No "solved" after deleting the tested facts | Held on the deletions tried |
| No real person, booking or business | Held |
| No claim of behaviour the demo lacks (lessons and article) | Held on reading |
| No picture of the built-in sample presented as the export | Held |

### Anti-Patterns and Open Review Findings

No TBD, FIXME, XXX, TODO or HACK marker and no local absolute path was found in the phase's changed files.

01-REVIEW.md has 7 warnings and 7 info findings, all dispositioned `open`. They were not reproduced here. None breaks a roadmap criterion on the shipped data.

| Finding | Severity | Why it matters for this phase |
|---------|----------|-------------------------------|
| WR-01 extra files in the state folder are loaded | Warning | Wrong answers; touches the state-file prohibition |
| WR-02 relative IRI puts the working directory into the export | Warning | A learner's lesson 7 file could disclose folder names |
| WR-04 a file named `shapes.ttl` is absorbed into the rules graph | Warning | Affects learner file naming |
| WR-06 rule text shows `{?other}` placeholders in the visualizer | Warning | A learner sees it on rule nodes |
| WR-03, WR-05, WR-07 | Warning | Mistyped `--data` with overlay; dropped labels; start-state test accepts any assertion (intended reasons confirmed here) |

Info: the visualizer checkout in use is at a later commit than the pinned 76f39d7 (the loader check was repeated against a copy of the pin). 01-VALIDATION.md is still `draft`.

### Gaps Summary

One gap. EXP-03 and the second half of roadmap criterion 1 are not met on this machine: the commands take about 33 to 34 s, and T14 passes only with about 1 s to spare when the machine is quiet. The export is not the cause; the rule check is.

If the budget is meant for a particular faster machine, that can be accepted instead of fixed:

```yaml
overrides:
  - must_have: "Checking and exporting at least 5,000 Tier 4 instances through the command line takes under 30 s"
    reason: "{reference machine and its measured time through the installed command}"
    accepted_by: "{name}"
    accepted_at: "{ISO timestamp}"
```

---

_Verified: 2026-12-16T01:09:24Z_
_Verifier: Claude (gsd-verifier)_

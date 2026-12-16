---
phase: 01-finish-the-class-demo
plan: 08
subsystem: publishing
tags: [screenshots, playwright-core, visualizer, article]
requires:
  - phase: 01-02
    provides: "o4t export (output/hotel-4tier.json)"
  - phase: 01-07
    provides: "spa overlay and graph ids tier3-spa and spa-ops (output/hotel-spa.json)"
provides:
  - "scripts/capture-article.mjs: retakes the three article screenshots from the export"
  - "docs/assets/article/hotel-tiers.webp, mobile-key.webp, spa-domain.webp (1920x1200)"
affects: [plan 01-09]
status: complete
completed: 2026-12-15
duration: 17min
commits: 1
plan_head_before: 64717c3a934157dd932ee251d64a979b0dd72d6c
plan_head_after: 6d4d6a27d770043e8cdecc1c54fe74c7da953104
actuals:
  tokens: 1400
  tasks: 2
  commits: 1
tech-stack:
  added: []
  patterns:
    - "a screenshot script checks for text only the export has before it takes a picture"
    - "a node is selected by clicking until any node is hit, then following the inspector's edge buttons; no node position is written down"
key-files:
  created:
    - scripts/capture-article.mjs
    - docs/assets/article/hotel-tiers.webp
    - docs/assets/article/mobile-key.webp
    - docs/assets/article/spa-domain.webp
  modified:
    - .gitignore
key-decisions:
  - "The spa screenshot selects the spa appointment, so the inspector names its links to the guest and reservation"
requirements-completed: [PUB-01]
coverage:
  - id: D1
    description: "Repeatable capture script that fails when the export is not loaded"
    requirement: PUB-01
    verification:
      - kind: manual_procedural
        ref: "node scripts/capture-article.mjs: exit 0; exit 1 with setInputFiles removed and with VISUALIZER_URL on another page"
        status: pass
    human_judgment: false
  - id: D2
    description: "Three screenshots from the export: four tiers, MobileKey_441 with its lineage, the spa domain"
    requirement: PUB-01
    verification: []
    human_judgment: true
    rationale: "Readability and content of pictures need a person"
---

# Phase 1 Plan 08: Article Screenshots Summary

Three article screenshots are taken from this project's export by a repeatable script that refuses to shoot when the export is not on screen.

## Tasks

| Task | Result | Commit |
|------|--------|--------|
| 1 Approve `playwright-core` (blocking-human) | approved by the user, no version pinned; 1.66.0 installed with `--no-save` | none |
| 2 Capture the screenshots from the export | done | 6d4d6a2 |

## Verification

- `scripts/verify.sh`: PASS 21/21 (local, idle machine).
- The capture script exits 0. It exits 1 with the file load removed (`"Rules R1-R4" is not on the page`) and when pointed at a page other than the visualizer.
- The marker strings (`Rules R1-R4`, `Tag Vocabulary`, `tier3-spa`, `spa-ops`) do not occur in the visualizer's source at 76f39d7, so the built-in sample cannot pass the check.
- `git status --porcelain` shows no node_modules and nothing under output/. The visualizer checkout's status is the same before and after; the build ran from `git archive` in a scratch directory, since removed.
- All three images were opened and looked at. No local path or personal detail is visible; the only addresses are the `example.org` identifiers of invented data.

## Deviations from Plan

**1. [Rule 3 - Blocking] `npm i` needs `--prefix .`** The repository has no `package.json` and a directory above it does, so the plain command could install outside the repository. The script's header gives the form with `--prefix .`.

**2. Preview server** Run as `node node_modules/vite/bin/vite.js preview --host 127.0.0.1 --port 4178 --strictPort`, in place of `pnpm exec`, to stop it by its own process id.

**3. View settings** Edge labels are off in the two overview shots, planes are off in the mobile key shot so the tier captions do not cover it, and the inspector's height limit is lifted there so the lineage shows.

## Issues Encountered

- `scripts/verify.sh` failed three times on `stress:test_scale` (38 to 42 s against a 30 s budget) while another program loaded the machine, and passed when it was idle. This plan changes no Python. The test has little margin on a busy machine.

## Facts for plan 01-09

- The visualizer's Cross-Tier Lineage for `MobileKey_441` lists only `mobile key` (Tier 3) and `authentication token` (Tier 2). It follows only edges between tiers, so the step within Tier 2 to information content entity, and on to BFO, is not listed. The article must not say the picture shows the chain up to BFO.
- In the spa picture the highlighted edges are that same lineage, which also walks down and reaches unrelated nodes. The appointment's own links are the ones listed in the inspector (`bookedBy` Jane D., `chargedTo` Reservation 8841).
- Node labels in the two overview pictures are too small to read at article width. Tier captions, the graph list and the inspector are readable.
- Link images as `../docs/assets/article/<name>.webp`.

## Pending human verification

- Open the three images under `docs/assets/article/`. Expected: readable labels; the first shows four tiers of this export, the second MobileKey_441's lineage, the third the spa graphs; no local paths or personal information on screen.

PUB-01 stays Pending in REQUIREMENTS.md until plan 01-09 writes the article.

## Known Stubs

None.

## Threat Flags

None.

## Self-Check: PASSED

The five plan files exist and commit 6d4d6a2 is an ancestor of HEAD.

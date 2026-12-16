# Roadmap: BFO-4-tier

## Overview

The roadmap first finishes the hotel class demo (Plan 001 Tasks 5-7), so that students can take a
whole course early. It then makes the model take new domains without core changes, proves that
with one new domain, and checks the result against open standards before adding the other
domains. Live integration and a graph database follow. The full course, articles and book close it,
ending with a real learner measured against the success metric.

The order of Phases 2-6 is a proposal. It draws on the stages in the scope brief, which the owner
has not approved.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): planned milestone work
- Decimal phases (2.1, 2.2): urgent insertions, run between their surrounding integers

- [ ] **Phase 1: Finish the Class Demo** - Export, `who-can-open`, seven lessons and article 2 (Plan 001 Tasks 5-7)
- [ ] **Phase 2: Domain Extension Path** - Add a domain without touching the core, proven by software development
- [ ] **Phase 3: Open Interoperability** - The model behaves the same in standard SHACL, Protégé and RDF tools
- [ ] **Phase 4: Remaining Domains** - Product management, IoT, cybersecurity and AI
- [ ] **Phase 5: Live Integration and Graph Database** - Live visualizer and tool exchange, and a graph database
- [ ] **Phase 6: Course, Articles and Book** - Full course, Substack, book draft and a learner trial

## Phase Details

### Phase 1: Finish the Class Demo

**Goal**: A student can take all seven lessons on the hotel model, from reading the tiers to viewing their own spa domain in the visualizer
**Depends on**: Nothing (first phase; Plan 001 Tasks 1-4 are done)
**Requirements**: EXP-01, EXP-02, EXP-03, CLI-01, CRS-01, PUB-01
**Success Criteria** (what must be TRUE):
  1. User runs `o4t export` twice and gets byte-identical scene documents that match the schema; checking and exporting 5,000 instances takes under 30 s
  2. User loads the exported file in the visualizer and sees the hotel model; with `OGV_DIR` set, the visualizer's loader test passes, and without it the test is reported as skipped
  3. Learner works through the 7 lessons, and each exercise fails on its start state and passes after its solution; `o4t who-can-open Room_204 --at TIME` answers the lesson 4 question
  4. In lesson 7, the learner adds a spa domain without editing Tiers 1-2, exports it and sees it in the visualizer
  5. Reader can read "Why four tiers in a hotel" with screenshots from the export, and every claim in it is something the demo does

**Plans:** 10/10 plans executed

Plans:
**Wave 1**
- [x] 01-01-PLAN.md — `o4t export`, visualizer loader test, scene schema (T12, T13)

**Wave 2** *(blocked on Wave 1 completion)*
- [x] 01-02-PLAN.md — Export limits and edge cases, 5,000-instance budget (T14)
- [x] 01-03-PLAN.md — `who-can-open` with guest merging, state chaining, `--fresh`, `--overlay`

**Wave 3** *(blocked on Wave 2 completion)*
- [x] 01-04-PLAN.md — Lesson harness (T15), lessons 1-2
- [x] 01-05-PLAN.md — Docs and site catalog for the new commands

**Wave 4** *(blocked on Wave 3 completion)*
- [x] 01-06-PLAN.md — Lessons 3-5
- [x] 01-07-PLAN.md — Lessons 6-7, including the spa domain

**Wave 5** *(blocked on Wave 4 completion)*
- [x] 01-08-PLAN.md — Article screenshots from the export

**Wave 6** *(blocked on Wave 5 completion)*
- [x] 01-09-PLAN.md — Article "Why four tiers in a hotel" and close-out

**Wave 7** *(gap closure; blocked on Wave 6 completion)*
- [x] 01-10-PLAN.md — Check inside the 30 s budget through the installed command (EXP-03)

**Planning notes:**
- Follow Plan 001 sections 4.3, 4.4 and 6-9. Limits: only `rdflib` and `pyshacl`; never write into the visualizer's checkout. `scripts/verify.sh` passes after each task.
- Order: export first. Lesson 7 and the article screenshots depend on it.
- Export must assign `tier` and `graphId` to files not listed in section 4.1, such as a learner's spa domain.
- Lesson 1's exercise is done by hand in the visualizer; T15 needs a checkable start state and solution for it.
- Affects the lessons: `who_can_open` does not merge guest records (lesson 4); `apply` does not read its own earlier state (lesson 6); the sample data leaves a key active after the stay, which should be labelled or fixed.
- `tests/stress/` is empty, so T14 needs a real test; an empty tier currently passes silently.

### Phase 2: Domain Extension Path

**Goal**: A learner can add a new domain by writing only new files
**Depends on**: Phase 1
**Requirements**: FND-01, FND-02, FND-03, DOM-01
**Success Criteria** (what must be TRUE):
  1. Learner follows the written guide and adds a domain with its own ontology, data, shapes and query files, with no change to Python source or Tiers 1-2
  2. User checks the software development sample data with no hotel data loaded: clean data has no findings, and the broken fixture gives the expected finding
  3. User exports the software development domain and sees it in the visualizer
  4. Maintainer changes the namespace IRI with one documented step, and `scripts/verify.sh` still passes
  5. Hotel lessons behave as they did after Phase 1

**Plans**: TBD

**Planning notes:**
- Today `check` loads one hotel shapes file, refuses graphs with no `hosp:Room`, and event behaviour is written in Python. See `codebase/CONCERNS.md`.
- Software development is a proposed first domain; the spec and the published software delivery articles can serve as input. Confirm with the owner.
- Before planning, ask whether Plan 001's dependency limit still applies.

### Phase 3: Open Interoperability

**Goal**: People using standard ontology tools get the same model and the same answers as `o4t` users
**Depends on**: Phase 2
**Requirements**: IOP-01, IOP-02, IOP-03
**Success Criteria** (what must be TRUE):
  1. User runs the published shapes in a standard SHACL validator and gets the same findings as `o4t check`, or a visible failure, never a silent pass
  2. User opens the ontology in Protégé without network access, with all imports resolved and no errors
  3. User exports to Turtle, JSON-LD and RDF/XML, and reading each file back gives the same triples

**Plans**: TBD

**Planning notes:**
- Needs the owner's namespace IRI decision.
- Known gaps: the injected check-time triple, the local re-declaration of BFO terms, and ignored `owl:imports`. Document each deliberate departure from BFO and CCO.

### Phase 4: Remaining Domains

**Goal**: Users can study and query product management, IoT, cybersecurity and AI as domains in the same four tiers
**Depends on**: Phase 3
**Requirements**: DOM-02, DOM-03, DOM-04, DOM-05
**Success Criteria** (what must be TRUE):
  1. User finds, for each of product management (including AI product management), IoT, cybersecurity and AI, classes that climb to BFO, invented sample data, a rule that catches its broken fixture and a query with an expected answer
  2. User checks IoT data and cybersecurity data with no hotel data loaded
  3. User exports each domain and sees it in the visualizer
  4. Existing hotel and software development checks and lessons still pass, and any shared concept added to the middle tier is listed with its reason

**Plans**: TBD

**Planning notes:**
- IoT and network security exist only as parts of the hotel demo (`tier3-iot-security.ttl`); they need separating.

### Phase 5: Live Integration and Graph Database

**Goal**: Users can work with the model live in the visualizer, another ontology tool and a graph database
**Depends on**: Phase 3 (Phase 4 is not required)
**Requirements**: INT-01, INT-02, GDB-01
**Success Criteria** (what must be TRUE):
  1. User changes the model and sees the change in the visualizer without exporting and loading by hand
  2. User loads the model into the chosen graph database and the project's queries give the same results as the file-based run
  3. User sends the model to another ontology tool over a live connection and reads it back without hand-editing files
  4. Learner can still complete the Phase 1 lessons after the integration work

**Plans**: TBD

**Planning notes:**
- Decide before planning: the graph database, the other exchange tool, and whether Plan 001's dependency and visualizer limits apply. A live link may need a visualizer change in its own repository.

### Phase 6: Course, Articles and Book

**Goal**: A newcomer can learn ontologies from the course, and readers can follow the work in articles and a book
**Depends on**: Phases 1-5
**Requirements**: CRS-02, CRS-03, PUB-02, PUB-03
**Success Criteria** (what must be TRUE):
  1. A learner new to the project completes the course exercises and extends the ontology to a new domain, using only the course material
  2. Learner can follow course lessons on further domains, interoperability and the graph database, each with an exercise that fails and then passes
  3. Reader can read the project's articles on Substack
  4. Owner has a complete book draft reusing the course and article material, and the public repository contains none of the manuscript

**Plans**: TBD

**Planning notes:**
- Confirm the audience first. Criterion 1 needs a real person, not only automated tests.
- The owner publishes to Substack. Articles can be drafted as earlier phases finish.

## Progress

**Execution Order:**
Phases execute in numeric order: 1, 2, 3, 4, 5, 6

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Finish the Class Demo | 10/10 | In Progress | - |
| 2. Domain Extension Path | 0/TBD | Not started | - |
| 3. Open Interoperability | 0/TBD | Not started | - |
| 4. Remaining Domains | 0/TBD | Not started | - |
| 5. Live Integration and Graph Database | 0/TBD | Not started | - |
| 6. Course, Articles and Book | 0/TBD | Not started | - |

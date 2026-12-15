# Requirements: BFO-4-tier

**Defined:** 2026-12-14
**Core Value:** Students can learn it: a new learner completes the course exercises and extends the ontology to a new domain.

"T" numbers refer to the test matrix in `docs/plans/001-four-tier-demo.md` (Plan 001). The scope
brief states goals without acceptance criteria, so entries marked **(proposed)** carry a test
written during roadmapping that the owner has not confirmed. `REQ-` names point to
`intel/requirements.md`.

## v1 Requirements

### Scene Export and Command Line

- [x] **EXP-01**: User can run `o4t export` and get a JSON scene document (`schemaVersion` `1.0.0`, Plan 001 section 4.4) that matches `schemas/scene-1.0.0.schema.json` and is byte-identical between runs in any load order (T12; REQ-scene-export)
- [x] **EXP-02**: User can load the exported document in the ontology visualizer; with `OGV_DIR` set its own loader accepts it, and without it the test is reported as skipped (T13; REQ-scene-export)
- [x] **EXP-03**: User can check and export 5,000 instances in under 30 s (T14; REQ-scene-export)
- [x] **CLI-01**: User can run `o4t who-can-open ROOM --at TIME` (Plan 001 section 4.3 contract, not yet on the command line)

### Course

- [ ] **CRS-01**: Learner can work through the 7 lessons of Plan 001 section 8; each exercise fails on its start state and passes after its solution (T15; REQ-class-lessons)
- [ ] **CRS-02**: Learner can take a full ontology course that goes beyond the hotel demo to further domains, interoperability and graph database use (REQ-ontology-course) (proposed)
- [ ] **CRS-03**: A new learner completes the course exercises and extends the ontology to a new domain using only the course material (owner success metric)

### Publishing

- [ ] **PUB-01**: Reader can read "Why four tiers in a hotel" (`articles/why-four-tiers-in-a-hotel.md`, Plan 001 section 9) with screenshots from the export, claiming only what the demo does (REQ-hotel-article)
- [ ] **PUB-02**: Reader can read the project's articles on Substack (REQ-substack-articles) (proposed)
- [ ] **PUB-03**: Owner has a complete book draft that reuses the course and article material, with no manuscript content in the public repository (REQ-book) (proposed: "complete draft")

### Foundations

- [ ] **FND-01**: Maintainer can change the namespace IRI with one documented step, and all checks still pass (proposed)
- [ ] **FND-02**: Maintainer can add a domain as its own ontology, data, shapes and query files, without editing Python source or Tiers 1-2, and check it on its own (REQ-reusable-design) (proposed)
- [ ] **FND-03**: Learner can follow a written guide, with an exercise, to add a new domain (success metric) (proposed)

### Domains

Hospitality already exists. A domain is done when its classes climb to BFO and it has invented
sample data, at least one rule with a broken fixture, at least one query, and an export the
visualizer loads (proposed bar).

- [ ] **DOM-01**: User can use a software development domain (REQ-more-domains)
- [ ] **DOM-02**: User can use a product management domain, including AI product management (REQ-more-domains)
- [ ] **DOM-03**: User can use an IoT domain without hotel data (REQ-more-domains)
- [ ] **DOM-04**: User can use a cybersecurity domain without hotel data (REQ-more-domains)
- [ ] **DOM-05**: User can use an AI domain (REQ-more-domains)

### Interoperability

- [ ] **IOP-01**: User running the published shapes in a standard SHACL validator gets the same findings as `o4t check`, or a visible failure, never a silent pass (REQ-open-interoperability) (proposed)
- [ ] **IOP-02**: User can open the ontology in Protégé with imports resolved and no errors (REQ-open-interoperability) (proposed)
- [ ] **IOP-03**: User can export the model in W3C RDF formats (Turtle, JSON-LD, RDF/XML) that other tools read without losing triples (REQ-open-interoperability, REQ-tool-integration) (proposed: format list)

### Integration and Graph Database

- [ ] **INT-01**: User sees a model change in the visualizer without a manual export-and-load step (REQ-tool-integration) (proposed reading of "live")
- [ ] **INT-02**: User can exchange the model with at least one other ontology tool over a live connection; the tool is not yet chosen (REQ-tool-integration) (proposed)
- [ ] **GDB-01**: User can load the model into a graph database and run the project's queries with the same results as the file-based run; the database is not yet chosen (REQ-graph-database) (proposed)

## v2 Requirements

Candidates from the codebase map, not requested by the owner. Not in the roadmap.

- **PKG-01**: User can run `o4t` from an installed package, outside a source checkout
- **OPS-01**: Every push runs `scripts/verify.sh` and checks that generated site files are current

## Out of Scope

| Feature | Reason |
|---------|--------|
| Book manuscript in this repository | The repository is public |
| Real personal or booking data | All sample data is invented |
| The original spec's software-factory design and its LinkML pipeline | Replaced by Plan 001 |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| EXP-01 | Phase 1 | Complete |
| EXP-02 | Phase 1 | Complete |
| EXP-03 | Phase 1 | Complete |
| CLI-01 | Phase 1 | Complete |
| CRS-01 | Phase 1 | Pending |
| PUB-01 | Phase 1 | Pending |
| FND-01 | Phase 2 | Pending |
| FND-02 | Phase 2 | Pending |
| FND-03 | Phase 2 | Pending |
| DOM-01 | Phase 2 | Pending |
| IOP-01 | Phase 3 | Pending |
| IOP-02 | Phase 3 | Pending |
| IOP-03 | Phase 3 | Pending |
| DOM-02 | Phase 4 | Pending |
| DOM-03 | Phase 4 | Pending |
| DOM-04 | Phase 4 | Pending |
| DOM-05 | Phase 4 | Pending |
| INT-01 | Phase 5 | Pending |
| INT-02 | Phase 5 | Pending |
| GDB-01 | Phase 5 | Pending |
| CRS-02 | Phase 6 | Pending |
| CRS-03 | Phase 6 | Pending |
| PUB-02 | Phase 6 | Pending |
| PUB-03 | Phase 6 | Pending |

**Coverage:**
- v1 requirements: 24 total
- Mapped to phases: 24
- Unmapped: 0

---
*Requirements defined: 2026-12-14*
*Last updated: 2026-12-14 after roadmap creation*

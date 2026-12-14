# Requirements

The scope brief (precedence 0) is the only PRD. It states goals without acceptance criteria.
The last three entries are Plan 001 Tasks 5-7, which the brief folds into the GSD roadmap; their
detail is quoted from Plan 001 (precedence 1). Tasks 1-4 are done (CHANGELOG.md) and have no entry.

## REQ-reusable-design
- source: .planning/scope-brief.md
- description: The project grows past the Plan 001 demo. Design new work so that domains, course, articles and book can reuse it.
- acceptance: absent
- scope: all new work

## REQ-more-domains
- source: .planning/scope-brief.md
- description: More domains: hospitality, software development, product management (including AI product management), IoT, cybersecurity, AI.
- acceptance: absent
- scope: domains

## REQ-tool-integration
- source: .planning/scope-brief.md
- description: Live integration with the ontology visualizer and other ontology exchange tools.
- acceptance: absent
- scope: ontology visualizer, ontology exchange tools

## REQ-graph-database
- source: .planning/scope-brief.md
- description: Graph database integration. The database choice is an open question.
- acceptance: absent
- scope: graph database

## REQ-open-interoperability
- source: .planning/scope-brief.md
- description: Open interoperability: W3C standards, SHACL, Protégé and other tools.
- acceptance: absent
- scope: W3C standards, SHACL, Protégé

## REQ-ontology-course
- source: .planning/scope-brief.md
- description: A full course on ontologies.
- acceptance: absent
- scope: ontology course

## REQ-substack-articles
- source: .planning/scope-brief.md
- description: Articles on Substack.
- acceptance: absent
- scope: Substack articles

## REQ-book
- source: .planning/scope-brief.md
- description: A book. The manuscript stays out of the public repository.
- acceptance: The manuscript stays out of the public repository.
- scope: book

## REQ-scene-export
- source: .planning/scope-brief.md; docs/plans/001-four-tier-demo.md (Task 5, sections 4.4, 6, 11)
- description: "Export. `export.py`, JSON Schema, conformance test. T12, T13, T14. Load the result in the visualizer and look at it."
- acceptance:
  - T12: export twice, shuffled load order. Identical bytes, matches schema.
  - T13: export through the visualizer loader. Valid.
  - T14: 5,000 instances. Check and export under 30 s.
  - `scripts/verify.sh` passes at the end of the task.
  - Contract detail: section 4.4 of Plan 001, quoted in `context.md`.
- scope: JSON scene export, visualizer

## REQ-class-lessons
- source: .planning/scope-brief.md; docs/plans/001-four-tier-demo.md (Task 6, sections 6, 8)
- description: "Lessons. `docs/class/NN-*.md`, exercises, solutions. T15."
- acceptance:
  - T15: each lesson's exercise on its start state, then its solution. Fails, then passes.
  - `scripts/verify.sh` passes at the end of the task.
  - Outline: the 7 lessons in section 8 of Plan 001, quoted in `context.md`.
- scope: course lessons

## REQ-hotel-article
- source: .planning/scope-brief.md; docs/plans/001-four-tier-demo.md (Task 7, section 9)
- description: "Article 2. `articles/why-four-tiers-in-a-hotel.md`, with screenshots from Task 5."
- acceptance:
  - "Four tiers in a hotel": a guest checks in, and one event touches the property system, door lock, thermostat and network.
  - Follow `MobileKey_441` up to BFO; show one modelling mistake and its fix; show a rule catching a stale key; show what adding the spa domain changes.
  - Claims are limited to what the demo actually does.
  - `scripts/verify.sh` passes at the end of the task.
- scope: article, depends on Task 5 screenshots

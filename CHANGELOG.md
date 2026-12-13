# Changelog

This project follows [Keep a Changelog](https://keepachangelog.com/) and
[Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-12-12

First release: plan Tasks 1-3 of [Plan 001](docs/plans/001-four-tier-demo.md).

### Added

- A four-tier model of one hotel stay: BFO subset, middle tier, hospitality and IoT/security
  domains, and sample instances.
- A loader that rejects a bad file whole, and guest-record merging on loyalty number.
- The `who_can_open` SPARQL query.
- Rules R1-R4 as SHACL shapes, and the `o4t check` command.
- Two articles on four-tier ontologies.
- Documentation hub, user manual, diagrams, logo and icons, and rendered command examples.

### Known limitations

- No events, export or lessons yet; `who_can_open` has no command and does not merge guest records.
- Runs from a source checkout only.
- No license file.

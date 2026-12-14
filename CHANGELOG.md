# Changelog

This project follows [Keep a Changelog](https://keepachangelog.com/) and
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- GitHub Pages site in `docs/` with an in-page Markdown viewer.
- Two articles on a four-tier ontology for software delivery, with two diagrams.
- Articles are readable on the site.
- Apache License 2.0.
- `o4t apply` for check-in and check-out events, with example event files (plan Task 4).
- SKOS data-sensitivity tags, with a query that follows broader tags.
- A second and third sample reservation, and devices for Room 205.
- Screenshots of the companion 3D visualizer in the README and on the site, with a capture script.

### Changed

- The tiers diagram runs left to right and takes less room in the README.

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

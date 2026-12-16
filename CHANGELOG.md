# Changelog

This project follows [Keep a Changelog](https://keepachangelog.com/) and
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- GitHub Pages site in `docs/` with an in-page Markdown viewer.
- Two articles on a four-tier ontology for software delivery, with two diagrams.
- Articles are readable on the site.
- Apache License 2.0.
- A class of seven lessons in `docs/class/`, each with a start folder, a solution and a check
  (plan Task 6).
- The article "Why four tiers in a hotel", with three screenshots taken from this model's export
  and a capture script (plan Task 7).
- `o4t apply` for check-in and check-out events, with example event files (plan Task 4).
- SKOS data-sensitivity tags, with a query that follows broader tags.
- A second and third sample reservation, and devices for Room 205.
- Screenshots of the companion 3D visualizer in the README and on the site, with a capture script.
- `o4t export`, which writes the model as a scene document for the visualizer, with a JSON Schema
  in `schemas/`.
- `o4t who-can-open ROOM --at TIME`.
- `--fresh` on `check`, `who-can-open` and `apply`, and `--overlay DIR` on `check`, `who-can-open`
  and `export`.

### Changed

- The tiers diagram runs left to right and takes less room in the README.
- `apply`, `check` and `who-can-open` continue from `output/state/state.ttl` when an earlier
  `apply` left one, and say so on standard error. Use `--fresh` to start from `data/`.
- `who_can_open` merges guest records that share a loyalty number, as `check` does, and names the
  record the key was issued to.
- `o4t check` parses each rule query once, so large checks are much faster; findings are unchanged.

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

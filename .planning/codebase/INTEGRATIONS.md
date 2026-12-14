---
last_mapped_commit: 8fc789b639e106d31e09abf6fe0a5d8b5d2447ad
last_mapped_at: 2026-12-13
---
# External Integrations

**Analysis Date:** 2026-12-13

## APIs & External Services

**Web services:**
- None called at runtime. The Python library and CLI operate only on local Turtle, SPARQL and JSON files.
- Playwright (`playwright-core` 1.66.0) drives a locally launched Chromium in `scripts/capture-visualizer.mjs` to capture screenshots of the visualizer. It is a developer tool and makes no remote API calls.

**External tools (local binaries):**
- Inkscape - SVG to PNG rendering via `scripts/render-graphics.py` and `scripts/make_brand.py`
  - Invocation: `subprocess` with `--export-type=png`

**Linked external resources (references only, not called by code):**
- Ontology namespaces: `http://purl.obolibrary.org/obo/BFO_` (BFO upper ontology IRIs), `https://example.org/o4t/*` (demo namespaces for hospitality, IoT, data and middle tiers), `http://www.w3.org/ns/shacl` (SHACL vocabulary)
- Site URL and repository links embedded in generated pages by `scripts/make_pages.py`
- Raw GitHub content URLs referenced in the site Markdown viewer and tests (`tests/unit/test_pages.py`)

## Data Storage

**Databases:**
- None. No database server, ORM or client library is used.
- Data is held in in-memory `rdflib.Graph` instances loaded from files:
  - Ontology: `ontology/tier1-bfo.ttl`, `ontology/tier2-middle.ttl`, `ontology/tier3-hospitality.ttl`, `ontology/tier3-iot-security.ttl`, `ontology/tier3-vocabulary.ttl`
  - Data: `data/hotel-ops.ttl`, `data/smart-building.ttl`, `data/security-network.ttl`
  - Constraints: `shapes/hotel.shacl.ttl` (validated with `pyshacl`)
  - Queries: `queries/tagged.rq`, `queries/who_can_open.rq`
- Loader and graph code: `src/ontology4tier/loader.py`

**File Storage:**
- Local filesystem only
- Generated artifacts are written to `output/` (git-ignored except `output/README.md`) and `target/verify/` (verification results)
- Event inputs: `events/check-in-206.json`, `events/check-in-8841.json`, `events/check-in-8850.json`, `events/check-out-8841.json`, processed by `src/ontology4tier/events.py`

**Caching:**
- None

## Authentication & Identity

**Auth Provider:**
- Not applicable to the Python library. Identity is modelled as RDF data, not as authentication.
  - Implementation: `src/ontology4tier/identity.py` and `src/ontology4tier/access.py` resolve identities and access rights from the graph
- Static site: no authentication

## Monitoring & Observability

**Error Tracking:**
- None

**Logs:**
- Standard output from the CLI (`src/ontology4tier/cli.py`) and from scripts
- Verification logs: `target/verify/<stage>/log`, summary in `target/verify/summary.tsv` (`scripts/verify.sh`)
- JUnit XML: `target/verify/junit.xml`

## CI/CD & Deployment

**Hosting:**
- GitHub Pages for the static site built from `docs/` (`scripts/make_pages.py`, `docs/`)

**CI Pipeline:**
- No CI workflow files detected (no `.github/workflows/` in the repository)
- Local gate: `scripts/verify.sh` (`--quick` for lint, smoke and unit; full run includes integration, system, perf, stress, torture and security tiers)

## Environment Configuration

**Required env vars:**
- None detected. No `os.environ`, `getenv` or `process.env` usage found in project source.

**Secrets location:**
- Not applicable. The repository contains no credential or secret requirements. No `.env` files were read during this analysis.

## Webhooks & Callbacks

**Incoming:**
- None. Check-in and check-out events are read from local JSON files in `events/`, not received over HTTP.

**Outgoing:**
- None

---

*Integration audit: 2026-12-13*

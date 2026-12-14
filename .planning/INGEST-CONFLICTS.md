## Conflict Detection Report

Sources and precedence (lower wins):
- .planning/scope-brief.md (PRD, 0)
- docs/plans/001-four-tier-demo.md (DOC, 1), "Plan 001" below
- spec/You-said-Help-me-draft-a-quick-article-on-4-tier-o.md (SPEC, 2), "spec" below

### BLOCKERS (0)

None.

### WARNINGS (0)

None.

### INFO (9)

[INFO] Auto-resolved: Plan 001 > spec on demo domain
  Found: spec builds a software factory, cloud IT and SOC demo; Plan 001 builds a hotel, smart building and network security demo and "Replaces the earlier software-factory version"
  Note: Plan 001 wins. The spec's bridge predicates and deployment temporal model are not adopted. The scope brief lists software development and cybersecurity as later domains, so the spec may serve as input there; no source says so.

[INFO] Auto-resolved: Plan 001 > spec on schema authoring
  Found: spec requires LinkML YAML compiled to OWL, SHACL and Pydantic; Plan 001 section 4.1 requires hand-written Turtle
  Note: Plan 001 wins.

[INFO] Auto-resolved: Plan 001 > spec on runtime and storage
  Found: spec uses docker-compose with Oxigraph or Fuseki (and names Neo4j or an RDF triple store as options); Plan 001 section 5 allows only rdflib and pyshacl, with no server, Docker or network
  Note: Plan 001 wins for the demo. Graph database choice is an open question in .planning/scope-brief.md, so the spec's options are not adopted and not ruled out for later work.

[INFO] Auto-resolved: Plan 001 > spec on interface and layout
  Found: spec defines `make compile|ingest|gate|audit`, a CI/CD policy gate and a `schemas/`, `pipeline/`, `queries/` layout; Plan 001 defines the `o4t` CLI, rules R1-R4, `scripts/verify.sh` and a different layout
  Note: Plan 001 wins.

[INFO] Auto-resolved: Plan 001 > spec on identifiers
  Found: spec mints `urn:enterprise:...` URNs; Plan 001 section 4.1 uses namespaces under `https://example.org/o4t/` and real BFO 2020 IRIs in Tier 1
  Note: Plan 001 wins for the existing model. The scope brief lists the namespace IRI as open (see below).

[INFO] Auto-resolved: Plan 001 > spec on reuse of standards
  Found: spec says to import UCO, STIX 2.1, D3FEND, SPDX or CycloneDX, SLSA, OSLC and ITIL/CMDB or CIM; Plan 001 uses a local middle tier, a local namespace, and `skos:closeMatch` to CCO terms checked against a pinned release
  Note: Plan 001 wins for the demo. The scope brief's "open interoperability" goal does not name these vocabularies.

[INFO] Auto-resolved: scope brief > Plan 001 on integration and graph database
  Found: .planning/scope-brief.md wants live integration with the visualizer and exchange tools, and graph database integration; Plan 001 states the only contract is the JSON scene document, no visualizer change, no web service, and no server
  Note: The brief wins for work beyond the demo. Plan 001 limits still describe Tasks 5-7. No source says whether "only rdflib and pyshacl" or "never write into the visualizer's checkout" (Plan 001 section 5) still binds the new stages; decide this when planning the integration stage.

[INFO] Auto-resolved: scope brief > Plan 001 on audience, course and namespace
  Found: .planning/scope-brief.md lists audience and namespace IRI as open and asks for a full course; Plan 001 assumes students who know Python and git but not RDF, 7 lessons, and `https://example.org/o4t/`
  Note: The brief wins. Plan 001 values are provisional assumptions for Tasks 5-7; the brief's questions stay open.

[INFO] Cross-references and coverage
  Found: the only cross-reference inside the ingest set is Plan 001 -> spec; no cycles. There are no ADRs.
  Note: Plan 001 also cites `spec/hospitality-ontology-build-spec.md` and `src/ingest/hospitalitySample.ts` in the separate visualizer repository (source of the event side effects in section 4.3); neither was ingested. Task status (1-4 done) comes from CHANGELOG.md and .planning/scope-brief.md.

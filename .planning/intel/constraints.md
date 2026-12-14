# Constraints

From the one SPEC, a Gemini chat export (precedence 2, classifier confidence medium). Content is quoted
from the source. Entries marked OVERRIDDEN or NOT ADOPTED lose to Plan 001 (precedence 1) and must not
be planned as written. See `../INGEST-CONFLICTS.md`.

## Four-tier architectural framework
- source: spec/You-said-Help-me-draft-a-quick-article-on-4-tier-o.md
- type: schema
- content:

    To implement a 4-tier ontology across cybersecurity, IT, and software factories, structure your data model from abstract enterprise governance down to real-time machine telemetry. This architectural approach—often aligned with standards like BFO (Basic Formal Ontology), CCO (Common Core Ontologies), and UCO (Unified Cyber Ontology)—resolves data silos by allowing CI/CD pipelines, infrastructure inventories, and security operations centers (SOC) to share a single semantic graph.

    The 4-Tier Architectural Framework

    TierNameScope & PurposeCybersecurity ExamplesIT & Infrastructure ExamplesSoftware Factory ExamplesTier 1Upper / FoundationalDomain-independent abstractions (Entities, Processes, Time, Space, Roles).Agent, Event, TemporalRegionPhysicalObject, System, LocationArtifact, Process, CapabilityTier 2Mid-Level / CoreCross-domain operational concepts shared by IT, Dev, and Sec.Identity, Asset, Policy, RiskHost, Network, Service, ConfigurationRepository, Build, Environment, ReleaseTier 3Domain-SpecificSpecialized industry schemas and frameworks (STIX, D3FEND, SPDX, ITIL).Vulnerability (CVE), ThreatActor, Malware, MitigationIncident, ChangeRequest, CMDB_CI, SubnetSBOM, PipelineStage, ContainerImage, SAST_FindingTier 4Instance / TelemetryLive operational data, logs, and concrete instantiations.CVE-2026-1042, Alert_9981, IP_10.0.4.22aws-ec2-i-09ab8c, Ticket_INC4021git-sha-8f92a1, Build_Run_442, docker.io/app:v1.4

## Backbone standards for Tiers 1-3
- source: spec/You-said-Help-me-draft-a-quick-article-on-4-tier-o.md
- type: schema
- content:

    [OVERRIDDEN IN PART for the demo: Plan 001 uses a local middle tier and local namespaces with skos:closeMatch to checked CCO terms.]

    Select Your Backbone Standards (Tiers 1–3)

    Do not build the upper and domain tiers from scratch; map existing standards into your hierarchy:

    Tier 1: Adopt BFO or OWL Thing primitives so all downstream classes share consistent logic for continuants (assets, code) and occurrents (builds, attacks, scans).
    Tier 2: Define a unified Enterprise Core (e.g., using CCO or a stripped-down TOGAF/ArchiMate model) where IT_Host, Build_Runner, and Attack_Target all inherit from a single ComputingAsset class.
    Tier 3: Import established domain ontologies:
    Cybersecurity: Unified Cyber Ontology (UCO), STIX 2.1, and MITRE D3FEND.
    Software Factory: SPDX or CycloneDX (for SBOMs), SLSA (supply chain provenance), and OSLC (lifecycle integration).
    IT Operations: ITIL/CMDB schemas or CIM (Common Information Model).

## Cross-domain bridge predicates
- source: spec/You-said-Help-me-draft-a-quick-article-on-4-tier-o.md
- type: schema
- content:

    [NOT ADOPTED in the demo: Plan 001 replaces the software-factory domain with a hotel.]

    The primary value of a 4-tier ontology is connecting entities across domains at Tier 2 and Tier 3 using explicit object properties (predicates):

    Dev-to-IT: ContainerImage (Tier 3 Dev) \(\xrightarrow{\text{deployedOn}}\) KubernetesCluster (Tier 3 IT).
    Dev-to-Sec: SBOM_Component (Tier 3 Dev) \(\xrightarrow{\text{hasVulnerability}}\) CVE (Tier 3 Sec).
    Sec-to-IT: ThreatIndicator (Tier 3 Sec) \(\xrightarrow{\text{observedOn}}\) NetworkInterface (Tier 2 Core).

        -   _Bridge Predicates:_ Define `deployedOn` (`ContainerImage` $\rightarrow$ `KubernetesCluster`), `hasVulnerability` (`SBOM_Component` $\rightarrow$ `Vulnerability`), and `observedOn` (`ThreatIndicator` $\rightarrow$ `NetworkInterface`) in `enterprise_graph.yaml`.

## Storage and modeling stack
- source: spec/You-said-Help-me-draft-a-quick-article-on-4-tier-o.md
- type: nfr
- content:

    [OVERRIDDEN for the demo: Plan 001 uses hand-written Turtle, rdflib and pyshacl only, no server. Graph database choice is open (scope brief).]

    Schema & Modeling: Use OWL 2 (Web Ontology Language) or SHACL (Shapes Constraint Language) for validation. Author ontologies in Protégé or manage them as code using LinkML (which compiles YAML schemas into OWL, JSON-Schema, and Python/Pydantic classes).
    Graph Engine: Deploy a Label Property Graph (LPG) (e.g., Neo4j) for high-speed traversal of CI/CD and network paths, or an RDF Triple Store (e.g., GraphDB, Amazon Neptune, Stardog) if you require native OWL reasoning and SPARQL federation.

## Tier 4 ingestion, identifiers and policy enforcement
- source: spec/You-said-Help-me-draft-a-quick-article-on-4-tier-o.md
- type: protocol
- content:

    [OVERRIDDEN IN PART for the demo: Plan 001 has JSON event files, no web service, and the https://example.org/o4t/ namespace.]

    Event-Driven Ingestion: Stream Tier 4 data from CI/CD webhooks (GitHub Actions, GitLab), scanners (Trivy, SonarQube), CMDBs (ServiceNow), and SIEM/EDR tools via Kafka or OpenTelemetry.
    Canonical URI / ID Minting: Enforce deterministic identifiers so disparate tools merge onto the same node. For example, normalize container digests (sha256:...), Git commit hashes, and cloud ARNs into a single URI pattern: urn:enterprise:asset:aws:ec2:i-09ab8c.
    Automated Reasoning & Policy Enforcement: Run SHACL shapes or graph queries in your CI/CD gates. For example: Block deployment if a Tier 4 Build produces an SBOM containing a component linked to a Tier 3 CVE with CVSS >= 8.0 that is exposed on a Tier 2 PublicNetwork.

## Modeling pitfalls to avoid
- source: spec/You-said-Help-me-draft-a-quick-article-on-4-tier-o.md
- type: nfr
- content:

    Over-modeling Tier 1: Keep Tier 1 minimal. Engineers rarely query Tier 1 directly; it exists only to prevent semantic collisions between Tier 3 models.
    Ingesting Raw Logs into the Graph: Keep high-volume, ephemeral logs (like raw firewall packets) in a data lake or SIEM. Only promote stateful entities, relationships, and high-signal alerts into Tier 4 of the knowledge graph.
    Neglecting Temporal State: Software factories and cloud IT are ephemeral. Model state transitions explicitly (e.g., validFrom / validTo timestamps on relationships) so you can answer historical audit questions like, "Which production clusters ran this vulnerable library last Tuesday?"

## Demo repository structure
- source: spec/You-said-Help-me-draft-a-quick-article-on-4-tier-o.md
- type: schema
- content:

    [OVERRIDDEN: Plan 001 sections 3, 4 and 7 define a different layout.]

    ```
    enterprise-4tier-ontology-demo/
    ├── README.md
    ├── docker-compose.yml              # Spins up RDF triple store (Oxigraph or Fuseki) + demo runner
    ├── Makefile                        # One-command targets: compile, validate, ingest, query
    ├── schemas/
    │   ├── linkml/
    │   │   ├── tier1_upper.yaml        # Minimal BFO-aligned continuant/occurrent primitives
    │   │   ├── tier2_core.yaml         # Shared ComputingAsset, Network, Identity, Risk classes
    │   │   ├── tier3_sec.yaml          # UCO/STIX-aligned Vulnerability, ThreatIndicator, Mitigation
    │   │   ├── tier3_it.yaml           # CMDB/ITIL-aligned Host, KubernetesCluster, Subnet
    │   │   ├── tier3_dev.yaml          # SPDX/SLSA-aligned Repository, BuildRun, ContainerImage, SBOM
    │   │   └── enterprise_graph.yaml   # Top-level import merging Tiers 1–3 + cross-domain bridges
    │   ├── compiled/                   # Auto-generated OWL (.ttl), SHACL (.shacl.ttl), and Pydantic models
    │   └── shapes/
    │       └── cicd_gate.shacl.ttl     # SHACL validation shapes enforcing deployment policy
    ├── pipeline/
    │   ├── uri_minter.py               # Deterministic URN generator for ARNs, Git SHAs, and digests
    │   ├── ingest_telemetry.py         # Maps sample JSON payloads into Tier 4 RDF triples
    │   └── policy_gate.py              # Runs SHACL validation + SPARQL blast-radius check
    ├── sample_data/
    │   ├── github_actions_build.json   # Tier 4 Dev telemetry (commit, build run, image digest)
    │   ├── trivy_sbom_scan.json        # Tier 4 Sec/Dev telemetry (SPDX components + CVE-2026-1042)
    │   ├── aws_cmdb_inventory.json     # Tier 4 IT telemetry (EC2 instance, EKS cluster, subnet)
    │   └── soc_alert_stream.json       # Tier 4 Sec telemetry (indicator observed on interface)
    └── queries/
        ├── blast_radius.sparql         # Traverses Dev -> IT -> Sec to find exposed workloads
        └── historical_audit.sparql     # Filters validFrom/validTo to reconstruct past cluster state

    ```

## Schema-as-code with LinkML
- source: spec/You-said-Help-me-draft-a-quick-article-on-4-tier-o.md
- type: schema
- content:

    [OVERRIDDEN: Plan 001 section 4.1 uses hand-written Turtle.]

    -   **Schema-as-Code (`schemas/linkml/`):** Author Tiers 1–3 in **LinkML** YAML so engineers edit readable schemas while generating standard **OWL 2 Turtle** (`.ttl`), **SHACL** shapes, and **Python Pydantic** models for the ingestion pipeline.

        -   _Bridge Predicates:_ Define `deployedOn` (`ContainerImage` $\rightarrow$ `KubernetesCluster`), `hasVulnerability` (`SBOM_Component` $\rightarrow$ `Vulnerability`), and `observedOn` (`ThreatIndicator` $\rightarrow$ `NetworkInterface`) in `enterprise_graph.yaml`.

## Canonical URI minter
- source: spec/You-said-Help-me-draft-a-quick-article-on-4-tier-o.md
- type: protocol
- content:

    [OVERRIDDEN for the demo: Plan 001 uses https://example.org/o4t/. Namespace IRI is open (scope brief).]

    -   **Canonical URI Minter (`pipeline/uri_minter.py`):** Implement deterministic URN normalization so separate telemetry files resolve to identical graph subjects:

        -   Cloud instances: `urn:enterprise:asset:aws:ec2:{instance_id}`

        -   Container images: `urn:enterprise:artifact:oci:{sha256_digest}`

        -   Vulnerabilities: `urn:enterprise:vuln:{cve_id}`

## Temporal reification of deployment edges
- source: spec/You-said-Help-me-draft-a-quick-article-on-4-tier-o.md
- type: schema
- content:

    [NOT ADOPTED in the demo: the deployment domain is replaced.]

    -   **Temporal Reification (`pipeline/ingest_telemetry.py`):** Attach `validFrom` and `validTo` ISO-8601 timestamps to deployment edges (using RDF-star or an intermediate `DeploymentState` node) so replacing an image updates historical lineage rather than deleting it.

## Lightweight graph runtime
- source: spec/You-said-Help-me-draft-a-quick-article-on-4-tier-o.md
- type: nfr
- content:

    [OVERRIDDEN for the demo: Plan 001 section 5 allows only rdflib and pyshacl; no server, Docker or network.]

    -   **Lightweight Graph Runtime (`docker-compose.yml`):** Use **Oxigraph** or **Apache Jena Fuseki** (fast startup, zero license friction, full SPARQL 1.1 + RDF-star support) paired with `pyshacl` in Python so the entire demo runs locally in under 15 seconds.

## Demo walkthrough commands
- source: spec/You-said-Help-me-draft-a-quick-article-on-4-tier-o.md
- type: api-contract
- content:

    [OVERRIDDEN: Plan 001 section 4.3 defines the `o4t` command line.]

    1.  **`make compile`**: Compiles LinkML YAML schemas into `schemas/compiled/ontology.ttl`.

    2.  **`make ingest`**: Parses the four JSON files in `sample_data/`, mints canonical URNs, and loads Tier 4 instance triples into the local triple store—automatically stitching `git-sha-8f92a1` $\rightarrow$ `docker.io/app:v1.4` $\rightarrow$ `CVE-2026-1042` $\rightarrow$ `aws-ec2-i-09ab8c` onto a public subnet.

    3.  **`make gate`**: Executes `pipeline/policy_gate.py`, which runs `cicd_gate.shacl.ttl` and `queries/blast_radius.sparql`, returning a non-zero exit code (`BLOCKED: Critical CVE-2026-1042 exposed on PublicNetwork via eks-prod-01`) to simulate a failing CI/CD check.

    4.  **`make audit`**: Runs `queries/historical_audit.sparql` against a timestamp from the prior week to demonstrate point-in-time state reconstruction.

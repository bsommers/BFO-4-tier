# Tracing a Release and an Incident Through a Knowledge Graph

An ontology earns its keep when it answers a question that no single tool can. This article asks three of a small software delivery graph, built on the [4-tier structure](a-4-tier-ontology-for-software-delivery.md), and then asks two it cannot answer. The graph is a companion example, [built in the ontology graph visualizer](https://github.com/bsommers/ontology-graph-visualizer/blob/7dbc082/src/ingest/saasDevOpsStack.ts) rather than in this repository; its data is invented. The results shown are what the queries returned on it.

## 1. What Is Behind the Running Service?

![From a repository to a running service, with the evidence about the image](../docs/diagrams/release-trace.svg)

A rollout names the workload it updates and the image it deploys. The image names the run that generated it, and the run names its repository:

```sparql
SELECT ?service ?image ?run ?repo WHERE {
  ?rollout cicd:updatesWorkload ?w ; cicd:deploysImage ?i .
  ?i prov:wasGeneratedBy ?r .
  ?r cicd:triggeredByRepo ?p .
  ?w rdfs:label ?service .  ?i rdfs:label ?image .
  ?r rdfs:label ?run .      ?p rdfs:label ?repo .
}
```

```text
svc-agent-orchestrator | ghcr.io/.../agent-orch:v2.4.1 | ci-run-#942 (main) | repo/agent-orchestrator
```

Four tools' worth of records, in one row. The query names no particular service, so it lists every rollout in the graph.

## 2. What Was Known About That Image?

```sparql
SELECT ?cve ?score ?status WHERE {
  ?rollout cicd:deploysImage ?i .
  ?scan sec:scansImage ?i ; sec:emitsFinding ?f .
  ?f rdfs:label ?cve ; prop:cvss ?score ; prop:status ?status .
}
```

```text
CVE-2026-4108 (CVSS 5.3) | 5.3 | mitigated
```

The same image also has a software bill of materials and a signature pointing at it. A release review can ask for all three at once, and ask which deployed images are missing one.

## 3. What Happened?

Because every class reaches BFO, one query collects events from every domain:

```sparql
SELECT ?label WHERE {
  ?x a/rdfs:subClassOf* bfo:BFO_0000015 ; rdfs:label ?label .
} ORDER BY ?label
```

```text
CIRT-2026-07 (Prompt Exfil Attempt)
PD-Page #118 (TTFT Latency Spike)
argocd-canary-orch-v2.4.1
ci-run-#942 (main)
scan-sast-semgrep-#942
scan-trivy-oci-#942
siem-rule-mcp-egress-anomaly
```

An incident case, a page, a rollout, a build and two scans: a starting timeline for anyone asking what changed. The last line is a detection rule, which is not an event. It appears because the model classes rules as detections and detections as processes. A query like this is a quick way to find such mistakes.

The result is not yet a timeline. These records carry no times, so the graph cannot say which came first. In a real system every occurrent needs a timestamp with a timezone.

## What the Graph Cannot Answer

**Which component had the alert?** The case was escalated from an alert, the alert was triggered by a rule, and a containment action on the edge proxy throttled a tenant. The alert is labelled "MCP Egress Probe", but no statement says which server or pod it observed. One MCP server is linked to the rule, because it queries it, which is a different thing. A person reading the labels can guess where the traffic came from; a query cannot.

**Which dependency carries the vulnerability?** The finding came from a scan of the image, and the image has a bill of materials, but the bill lists no packages. There is no path from the finding to the library that would need upgrading.

Both gaps are missing Tier 3 terms and Tier 4 facts: a relationship from an alert to the workload it observed, and package records inside the bill of materials. Tiers 1 and 2 would not change. That is the point of the structure, and also its limit: it gives a new fact a place to go, and it does not supply the fact.

## Writing Questions First

Before adding classes, write down the questions the graph must answer, as these five were. Each becomes a query with an expected result, and a failing one shows exactly what is missing. A model judged only by how complete its class list looks would have passed both of the cases above.

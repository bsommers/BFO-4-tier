# Documentation

[← Back to Project README](../README.md)

Browse it as a site: <https://bsommers.github.io/BFO-4-tier/>

The site is `docs/index.html`, written by `scripts/make_pages.py`. The Markdown viewer is built from
`site-src/`: run `npm ci && npm run build && npm run smoke` there.

## Reading order

1. [Purpose](purpose.md)
2. [User manual](usermanual/README.md), starting at [Getting started](usermanual/01-getting-started.md)
3. [Architecture](architecture.md)

## Class

[Seven hands-on lessons](class/README.md) on the hotel model, with exercises, solutions and checks.

## Articles

- [What is a 4-tier ontology?](../articles/what-is-a-4-tier-ontology.md)
- [Why you need a 4-tier ontology](../articles/why-you-need-4-tier-ontology.md)
- [Why four tiers in a hotel](../articles/why-four-tiers-in-a-hotel.md)
- [A 4-tier ontology for software delivery](../articles/a-4-tier-ontology-for-software-delivery.md)
- [Tracing a release through a knowledge graph](../articles/tracing-a-release-through-a-knowledge-graph.md)

The last two describe a companion software delivery model. Its ontology files are not in this
repository, and this package does not load or check it.

## Reference

| Page | Covers |
|---|---|
| [Running](running.md) | prerequisites, commands, flags, exit codes |
| [How-to](how-to.md) | recipes, CI, troubleshooting |
| [Ontology model](ontology-model.md) | tiers, classes, relationships, how to extend |
| [Rules](rules.md) | R1-R4 |
| [Identity and access](identity-and-access.md) | guest merging and `who_can_open` |
| [Diagrams](diagrams/README.md) | visual catalog |
| [Plan 001](plans/001-four-tier-demo.md) | contracts, test matrix and tasks |

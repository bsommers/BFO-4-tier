# Documentation

[← Back to Project README](../README.md)

Browse it as a site: <https://bsommers.github.io/BFO-4-tier/>

The site is `docs/index.html`, written by `scripts/make_pages.py`. The Markdown viewer is built from
`site-src/`: run `npm ci && npm run build && npm run smoke` there.

## Reading order

1. [Purpose](purpose.md)
2. [User manual](usermanual/README.md), starting at [Getting started](usermanual/01-getting-started.md)
3. [Architecture](architecture.md)

## Reference

| Page | Covers |
|---|---|
| [Running](running.md) | prerequisites, commands, flags, exit codes |
| [How-to](how-to.md) | recipes, CI, troubleshooting |
| [Ontology model](ontology-model.md) | tiers, classes, relationships, how to extend |
| [Rules](rules.md) | R1-R4 |
| [Identity and access](identity-and-access.md) | guest merging and `who_can_open` |
| [Diagrams](diagrams/README.md) | visual catalog |
| [Plan 001](plans/001-four-tier-demo.md) | contracts, test matrix, what is still to be built |

# Troubleshooting and FAQ

[← Manual](README.md) · [Project README](../../README.md)

Error messages and remedies are in the [troubleshooting table](../how-to.md#troubleshooting).

**Why does a clean check fail a week later?** The key in the sample data is still active after the
stay ends. That is rule R2 working.

**Why must I type every record?** Inference is off, so the rules see only what is stated.

**Can I query it with another tool?** The files are standard Turtle, so RDF tools can read them.
The rules expect the checked time as an extra triple, which `o4t check` adds.

**Is there a web interface or an export?** Not yet. See [Plan 001](../plans/001-four-tier-demo.md).


# Troubleshooting and FAQ

[← Manual](README.md) · [Project README](../../README.md)

Error messages and remedies are in the [troubleshooting table](../how-to.md#troubleshooting).

**Why does a clean check fail a week later?** The key in the sample data is still active after the
stay ends. That is rule R2 working.

**Why did a check come out clean, or differently, after I ran an event?** `apply` leaves
`output/state/state.ttl`, and `check` and `who-can-open` continue from it. The command says
`using state file ...` on standard error when it does. Add `--fresh` to ask about the sample data
instead, or delete `output/state/`.

**Why must I type every record?** Inference is off, so the rules see only what is stated.

**Can I query it with another tool?** The files are standard Turtle, so RDF tools can read them.
The rules expect the checked time as an extra triple, which `o4t check` adds.

**Is there a web interface or an export?** There is an export. `uv run o4t export` writes
`output/hotel-4tier.json`, which the separate ontology graph visualizer displays. This repository
has no web interface of its own. See [Running](../running.md#export).


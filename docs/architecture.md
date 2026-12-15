# Architecture

[← Documentation](README.md)

## Layers

![Components and data flow](diagrams/components.svg)

| Part | File | Role |
|---|---|---|
| Model, tiers 1-3 | `ontology/*.ttl` | classes and properties |
| Instances, tier 4 | `data/*.ttl` | the things that exist |
| Loader | `src/ontology4tier/loader.py` | merge files into one graph, or fail; also parse each file on its own |
| Model files | `src/ontology4tier/model.py` | choose the files to load: the seed data, the state file or an overlay |
| Identity | `src/ontology4tier/identity.py` | merge guest records |
| Rules | `src/ontology4tier/rules.py`, `shapes/hotel.shacl.ttl` | findings at a time |
| Access | `src/ontology4tier/access.py`, `queries/who_can_open.rq` | grants at a time, with guest records merged |
| Events | `src/ontology4tier/events.py`, `events/*.json` | apply a check-in or check-out, or refuse it |
| Export | `src/ontology4tier/export.py`, `schemas/scene-1.0.0.schema.json` | the model as a scene file for the visualizer |
| Command line | `src/ontology4tier/cli.py` | `o4t check`, `o4t who-can-open`, `o4t apply`, `o4t export` |

Runtime dependencies are `rdflib` and `pyshacl`.

## Check sequence

![Sequence of o4t check](diagrams/check-sequence.svg)

1. `cli.py` parses `--at` and requires a timezone.
2. It loads every file in `ontology/` and every `*.ttl` directly inside the data directory.
3. `loader.py` parses each file, rejects untrustworthy literals, merges the graphs, then rejects
   any term in the project or BFO namespaces that no file describes.
4. `rules.check` refuses a graph with no rooms, merges guest records into a new graph, and adds the
   checked time as one triple, `<urn:o4t:check> <urn:o4t:at> TIME`, for the SPARQL constraints.
5. `pyshacl` validates with inference off. Results become sorted `Finding(rule, focus, message)`.
6. A report that disagrees with its own verdict raises an error rather than passing.

## State and storage

There is no database. Graphs live in memory for one run. `merge_guests`, `check` and `apply` work
on new graphs and leave their input unchanged. Only `o4t apply` writes: it replaces `state.ttl` in
its output directory, after reading the Turtle back to confirm that it is the same graph, and
`o4t export` writes one file, `output/hotel-4tier.json` by default. `check`, `who-can-open` and
`apply` continue from `state.ttl` when it exists (`model.resolve_data`), unless `--data`, `--fresh`
or `--overlay` says otherwise. There is no networking.

## Applying an event

`apply` changes a copy of the graph, then runs the rules at the event's time on the graph before
and after. It refuses the event if a finding is new, or remains on something the event touched.

## Design decisions

| Decision | Reason |
|---|---|
| Inference off | Types must be stated, so a rule never passes on an inferred fact. Shapes require them. |
| Shapes target properties as well as classes | An untyped record is still checked. |
| Every unexpected error exits `2` | Python's own traceback status, `1`, would read as "violations". |
| Half-open intervals `[start, end)` | Adjacent stays never overlap. |
| Turtle written by hand | Students read the model directly. |

## Limitation: source checkout only

`cli.py`, `rules.py` and `access.py` find `ontology/`, `shapes/`, `queries/` and `data/` relative to
the source tree. Use the editable install that `uv sync` makes; an installed wheel would not carry
those files.

# Lesson 3: Middle and domain tiers

[← Course index](README.md) · [Lesson 2](02-bfo-kinds-and-roles.md) · [Project README](../../README.md)

You can take this lesson without lessons 1 and 2. It has its own start folder and work folder. If
the words tier, prefix or subclass are new, read the first section of lesson 1 and the "More
Turtle" section of lesson 2. Everything in the hotel is invented.

## Concept

### What belongs in which tier

Tier 1 holds the most general kinds, from BFO: material entity, role, process. Tier 2, the middle
tier, holds nouns that many fields share: person, organization, artifact, information content
entity. Tier 3 holds the terms of one field only: `hosp:Reservation` for a hotel, `iot:SmartLock`
for a building.

A test for the tier of a term: would a hospital, a bank and a hotel each use it unchanged? A
person yes, so it goes in tier 2. A reservation is a hotel's own idea, so it goes in tier 3. Put a
term too high and every other field inherits something that is not theirs. Put it too low and the
next field has to invent it again.

This model's tier 2 is a small local file, `ontology/tier2-middle.ttl`. It is modelled on the
Common Core Ontologies (CCO), a published middle tier, but it does not import them. Its terms
are in this model's own namespace.

### Prefixes and namespaces

A **namespace** is the first part of an IRI, shared by many names. A prefix is a short name for
a namespace (lesson 1). In this model:

| Prefix | Namespace | Whose |
|---|---|---|
| `obo:` | `http://purl.obolibrary.org/obo/` | BFO's, tier 1 |
| `mid:` | `https://example.org/o4t/mid#` | this model's, tier 2 |
| `hosp:` `iot:` | `https://example.org/o4t/hosp#`, `https://example.org/o4t/iot#` | this model's, tier 3 |

An IRI is a claim of ownership. Whoever runs a namespace decides what its terms mean and may
change or retire them. If you write a new class in someone else's namespace, you have made up a
meaning for their name. Later they may define a term with the same name and a different meaning,
or never heard of yours, and any data using your term quietly disagrees with theirs. So you do not
mint terms in another organisation's namespace. You mint them in your own, and you link them to
theirs: your class is a subclass of theirs, or says it is the same thing.

### Why a VLAN is information, not hardware

A VLAN (virtual local area network) is a way of splitting one physical network into separate
logical ones. There is no box called "the guest VLAN". It exists as configuration: a number, such
as 204, and rules in switches that say which ports carry it. Configuration is written down, so it
is information. In BFO's terms, information content entities are generically dependent
continuants: they can be copied to another disk and are still the same information.

Hardware is the other kind: a switch, a cable, a smart lock. Those are material entities, which
can be dropped, repaired and moved. The question to ask of a class is "could I pick up an
instance of it?" A smart lock yes. A VLAN no.

### Disputes are modelling choices

None of this is forced by logic. Some modellers file a VLAN under network nodes, as the visualizer
sample does, because it is an element of a network. Some mint a term in the CCO namespace
because the CCO is where they found the idea. These are choices with costs, and this course
makes different ones, for the reasons above: a VLAN is configuration, and a term belongs in the
namespace of whoever is accountable for it. The checker for this lesson tests those two choices
and nothing else.

## Worked example

The files in `docs/class/exercises/03/start` hold the sample's two mistakes. One file differs from
the main model: `ontology/tier3-iot-security.ttl`. Copy the folder and run the rules on it.

```bash
cp -r docs/class/exercises/03/start output/lesson-03
uv run o4t check --at 2026-11-25T12:00:00Z --overlay output/lesson-03
```

It prints:

```text
no findings
```

As in lesson 2, the rules do not judge how the model is built, so "no findings" says nothing
about these mistakes. Climb from a class towards tier 1 to see where it ends up. This Python
follows `rdfs:subClassOf` from the lock class and from the VLAN class, taking the first parent
each time:

```bash
uv run python - <<'EOF'
from pathlib import Path
from rdflib import RDFS, URIRef
from ontology4tier.model import load_model

graph, _ = load_model(overlay=Path("output/lesson-03"))
for name in ("SmartLock", "VLAN"):
    node = URIRef("https://example.org/o4t/iot#" + name)
    chain = []
    while node:
        chain.append(node.n3(graph.namespace_manager))
        node = next(iter(sorted(graph.objects(node, RDFS.subClassOf))), None)
    print(" -> ".join(chain))
EOF
```

```text
iot:SmartLock -> cco:IoTDevice -> mid:Artifact -> obo:BFO_0000040 -> obo:BFO_0000004 -> obo:BFO_0000002 -> obo:BFO_0000001
iot:VLAN -> mid:NetworkNode -> mid:Artifact -> obo:BFO_0000040 -> obo:BFO_0000004 -> obo:BFO_0000002 -> obo:BFO_0000001
```

Two things are wrong. The lock's chain passes through `cco:IoTDevice`, a class the file defines
in the `https://www.commoncoreontologies.org/` namespace, which is CCO's, not ours. The model
already has `mid:IoTDevice`. And both chains reach `obo:BFO_0000040`, BFO's material entity: the
VLAN has been filed as hardware.

Run the check to see it fail:

```bash
uv run pytest docs/class/test_lesson_03.py
```

It fails with the first thing wrong:

```text
AssertionError: a term is minted in someone else's namespace: ['https://www.commoncoreontologies.org/IoTDevice']
```

(The IRI is invented for this exercise. Real CCO terms have opaque numbered names. Do not look
for it there.)

## Exercise

Work in the copy you made, `output/lesson-03`. If you have not made it yet:
`cp -r docs/class/exercises/03/start output/lesson-03`.

Change `output/lesson-03/ontology/tier3-iot-security.ttl` so that:

1. No term is defined in the CCO namespace. Remove the class and its `cco:` prefix line, and make
   the three device classes (`iot:SmartLock`, `iot:HVACController`, `iot:LightingSystem`) subclasses
   of the model's own `mid:IoTDevice` again.
2. A VLAN is information. Make `iot:VLAN` a subclass of `mid:InformationContentEntity` instead of
   `mid:NetworkNode`.

Run the check until it passes:

```bash
uv run pytest docs/class/test_lesson_03.py
```

To use your file in the commands, add `--overlay output/lesson-03`. Do not delete the VLAN or
device classes to make the check pass: it fails if any of them is gone, because a fix that removes
the facts is not a fix. To start again, run `rm -rf output/lesson-03` and copy again.

## Hint

<details>
<summary>Show the hint</summary>

Three lines say `rdfs:subClassOf cco:IoTDevice` and need `mid:IoTDevice`. One line says
`rdfs:subClassOf mid:NetworkNode` under `iot:VLAN` and needs `mid:InformationContentEntity`. After
that nothing refers to `cco:IoTDevice`, so its three-line definition can go, and with it the
`@prefix cco:` line. The classes `iot:GuestVLAN` and `iot:RestrictedVLAN` need no edit: they are
subclasses of `iot:VLAN`, so they move with it.

</details>

## Answer explained

<details>
<summary>Show the answer</summary>

The solution folder, `docs/class/exercises/03/solution`, holds the same file as the main model.
The devices point at the model's own class:

```turtle
iot:SmartLock a owl:Class ;
    rdfs:label "smart lock" ;
    rdfs:subClassOf mid:IoTDevice .
```

and the VLAN is information:

```turtle
iot:VLAN a owl:Class ;
    rdfs:label "VLAN" ;
    rdfs:subClassOf mid:InformationContentEntity ;
    rdfs:comment "A VLAN is configuration, not hardware." .
```

`mid:InformationContentEntity` is a subclass of `obo:BFO_0000031`, BFO's generically dependent
continuant, so the VLAN class now climbs into the information side of tier 1 and not the
material side. `iot:GuestVLAN` and `iot:RestrictedVLAN` follow.

The check asks for each of these on purpose. No subject may be in the CCO namespaces, current or
old, so nothing was minted there. Each of the three VLAN classes is still a class, reaches the
BFO information class and does not reach material entity, so the VLAN was moved and not removed.
Each device class is still a class and reaches `mid:IoTDevice`, so pointing it at a class that
exists nowhere does not pass. And the rules still find nothing at 2026-11-25T12:00:00Z.

If you wanted the CCO's own device class, the way is to import their file and subclass their
term from yours, not to write a term in their namespace. This model does not import CCO, so it
uses its own `mid:IoTDevice`.

</details>
